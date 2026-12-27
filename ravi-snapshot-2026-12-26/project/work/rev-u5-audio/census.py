builder = {'sample_short','bed_edit','music_cut','word_moved','wrong_in_point','bed_not_extended','effect_in_bed','effect_in_mix'}
mine = ['bed_splice','bed_stretch','bed_loop','effect_in_bed','word_moved','loud_fill','stale_u4','mix_not_sum','pause_over']
canon = {'bed_splice':'music_cut'}
out=[m for m in mine if canon.get(m,m) not in builder]
print('reviewer plant kinds outside builder known-bad set:', out)
print('count_outside', len(out))
