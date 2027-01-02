// CPU evaluation of the Concept Space compositing controls.
// Input and output are in-place, contiguous top-down scene-linear RGB.
// The plan and mask stay local to a render thread. No frame images are cached.
#include <algorithm>
#include <cmath>
#include <complex>
#include <vector>

// Minimal FFTW3 single-precision ABI for systems with only the runtime.
extern "C" {
struct fftwf_plan_s;
using FFT = fftwf_plan_s *;
FFT fftwf_plan_dft_r2c_2d(int, int, float *, float (*)[2], unsigned);
FFT fftwf_plan_dft_c2r_2d(int, int, float (*)[2], float *, unsigned);
void fftwf_execute(const fftwf_plan_s *);
void fftwf_destroy_plan(FFT);
}

namespace {
#define OPTIC(label, value) constexpr auto label = value;
#include "glass.inc"
#undef OPTIC
using Complex = std::complex<float>;
using Plane = std::vector<float>;

struct Fog {
    const int w, h, nx, ny;
    Plane real;
    std::vector<Complex> spectrum, weights;
    FFT forward, inverse;

    Fog(int W, int H) : w(W / 2), h(H / 2),
        nx(w + radius + (w == 640 ? 16 : 6)), ny(h + radius + (h == 360 ? 8 : 16)),
        real(nx * ny), spectrum((nx / 2 + 1) * ny) {
        // Pad to a smooth FFT size. All pixels beyond the frame are transparent.
        auto raw = reinterpret_cast<float (*)[2]>(spectrum.data());
        constexpr unsigned estimate = 64;
        forward = fftwf_plan_dft_r2c_2d(ny, nx, real.data(), raw, estimate);
        inverse = fftwf_plan_dft_c2r_2d(ny, nx, raw, real.data(), estimate);
        double total = 0;
        // Blender 4.3 fog glow uses an isotropic exponential falloff with
        // a Hann window. Center the normalized kernel on the FFT origin.
        for (int y = -radius; y <= radius; ++y) {
            for (int x = -radius; x <= radius; ++x) {
                double a = x / double(radius), b = y / double(radius);
                double r = (a*a + b*b) * (2*radius+1) / 4.;
                auto hann = [](double t) { return .5 + .5 * std::cos(t*3.141592653589793); };
                float weight = std::exp(-9 * std::pow(r, .125)) * hann(a) * hann(b);
                real[(y+ny)%ny*nx + (x+nx)%nx] = weight;
                total += weight;
            }
        }
        fftwf_execute(forward);
        weights = spectrum;
        for (auto &v : weights) v /= float(total * nx * ny);
    }
    ~Fog() {
        fftwf_destroy_plan(forward);
        fftwf_destroy_plan(inverse);
    }
    void apply(float *rgb, float mix) {
        const int stride = 6*w;
        const float gain = std::min(1.f, 1+mix);
        const float keep = std::min(1.f, 1-mix);
        // Medium quality averages four samples, subtracts the brightness
        // threshold from HSV value and preserves hue and saturation.
        Plane bright(3*w*h);
        bool any = false;
        for (int y = 0; y < h; ++y) for (int x = 0; x < w; ++x) {
            const float *p = rgb + 2*y*stride + 6*x;
            float *q = bright.data() + 3*(y*w+x);
            for (int c = 0; c < 3; ++c)
                q[c] = .25f * (p[c]+p[c+3]+p[c+stride]+p[c+stride+3]);
            float v = std::max({q[0], q[1], q[2]});
            float k = v > threshold ? 1-float(threshold)/v : 0.f;
            any |= k > 0;
            for (int c = 0; c < 3; ++c) q[c] *= k;
        }
        if (!any && mix <= 0) return;
        for (int c = 0; c < 3; ++c) {
            std::fill(real.begin(), real.end(), 0.f);
            for (int y = 0; y < h; ++y) for (int x = 0; x < w; ++x)
                real[y*nx+x] = bright[3*(y*w+x)+c];
            fftwf_execute(forward);
            for (size_t i = 0; i < spectrum.size(); ++i) spectrum[i] *= weights[i];
            fftwf_execute(inverse);
            // Upsample on pixel centers. The missing neighbor at the
            // picture edge contributes black.
            for (int y = 0; y < h*2; ++y) {
                const int j = y/2;
                const int jy = j + (y%2 ? 1 : -1);
                auto at = [&](int x) {
                    if (x < 0 || x >= w) return 0.f;
                    return .75f*real[j*nx+x] + ((jy<0 || jy>=h) ? 0.f : .25f*real[jy*nx+x]);
                };
                float previous = 0, value = at(0);
                float *p = rgb+y*stride+c;
                for (int x = 0; x < w; ++x, p += 6) {
                    float next = at(x+1);
                    p[0] = keep*p[0] + gain*(.75f*value+.25f*previous);
                    p[3] = keep*p[3] + gain*(.75f*value+.25f*next);
                    previous = value;
                    value = next;
                }
            }
        }
    }
};

struct Aperture {
    struct Sample { int dst, src; float mask, u, v; };
    std::vector<Sample> points;
    int stride;
    Aperture(int w, int h) : stride(3*w) {
        Plane shape(w*h), soft(w*h);
        float g[2*softness+1], norm = 0;
        for (int k = -softness; k <= softness; ++k)
            norm += g[k+softness] = std::exp(-4.5f*k*k/(softness*softness));
        for (auto &a : g) a /= norm;
        for (int y = 0; y < h; ++y) for (int x = 0; x < w; ++x) {
            float a = x / float(w-1) - float(mask_x);
            float b = ((h-1-y) / float(h-1) - float(mask_y)) * h / w;
            shape[y*w+x] = a*a+b*b <= float(.25*diameter*diameter);
        }
        for (int y = 0; y < h; ++y) for (int x = softness; x < w-softness; ++x)
            for (int k = -softness; k <= softness; ++k)
                soft[y*w+x] += g[k+softness]*shape[y*w+x+k];
        int dx = -std::lround(pick_x*w)*enlarge - std::lround(place_x*w*enlarge);
        int dy = std::lround(place_y*h*enlarge);
        for (int y = softness; y < h-softness; ++y) for (int x = 0; x < w; ++x) {
            float m = 0;
            for (int k = -softness; k <= softness; ++k)
                m += g[k+softness]*soft[(y+k)*w+x];
            if (!m) continue;
            float a = ((x+.5f) + dx - .5f*w)/enlarge + .5f*w - .5f;
            float b = ((y+.5f) + dy - .5f*h)/enlarge + .5f*h - .5f;
            int ix = int(a), iy = int(b);
            if (ix<0 || iy<0 || ix>=w-1 || iy>=h-1) continue;
            points.push_back({3*(y*w+x), 3*(iy*w+ix), m, a-ix, b-iy});
        }
    }
    void apply(float *rgb, float mix) const {
        Plane enlarged;
        enlarged.reserve(points.size()*3);
        for (const auto &s : points) {
            const float *p = rgb + s.src;
            for (int c = 0; c < 3; ++c) {
                auto lerp = [&](const float *a) { return (1-s.u)*a[c]+s.u*a[c+3]; };
                enlarged.push_back((1-s.v)*lerp(p)+s.v*lerp(p+stride));
            }
        }
        size_t i = 0;
        for (const auto &s : points) {
            float *p = rgb + s.dst;
            float k = mix*s.mask;
            for (int c = 0; c < 3; ++c) p[c] = p[c]*(1-k) + k*enlarged[i++];
        }
    }
};

template<int N> void composite(float *rgb, float glare, float glass) {
    constexpr int w = 1280*N, h = 720*N;
    if (glare > -1) {
        static thread_local Fog fog(w,h);
        fog.apply(rgb,glare);
    }
    if (glass > 0) {
        static thread_local Aperture aperture(w,h);
        aperture.apply(rgb,glass);
    }
}
}
extern "C" void glass(float *rgb, float glare, float amount) {
    composite<1>(rgb,glare,amount);
}
extern "C" void glass2x(float *rgb, float glare, float amount) {
    composite<2>(rgb,glare,amount);
}
