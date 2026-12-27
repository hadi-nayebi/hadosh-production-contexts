"""Plain-Python ID census of a .blend library (no Blender session).

Reads the file-block headers, the ID name at the start of each
Object / Material / Collection block, and -- via the file's own SDNA
catalog -- each local Object's parent name and rest basis
(loc/rot/size/parentinv) and each VFont's filepath/packed flag
(Blender file format: header, BHead blocks, DNA1 catalog;
https://developer.blender.org/docs/features/core/blend_file/).
ID.name sits at offset 40 in the ID struct (next/prev/newid/lib/
asset_data pointers, then name[66] with its 2-char type prefix) in both
Blender 4.3 files measured here (u1_props, u2_props); every other field
offset comes from the SDNA in the file itself, never a hard-coded
struct layout. A zstd-compressed .blend (Blender 4.x default) is
decompressed with the zstd CLI, the same route
unit2-build/extract_spec.py already uses; an uncompressed file is read
directly. Anything else fails closed by name -- a census that cannot
be read must never read as an empty library that passes.

Why (U2-BUILDER-STATIC-OWNER, Dec 25 2026): GEN died in L4_anim on
static material owner 'Size | smaller' found 0 times. The material was
in FIX1 and in the spec, but the assets extraction had replaced it on
its only user (Ink | smaller) with the shared axis material, so it was
orphaned and purged on save; linking the collections never brought it
into the shot. Spec-side checks seeded from the spec cannot see that:
the gate has to count owners in the actual library file, before a
Blender session is admitted.

Why parents/basis/fonts (U2-BUILDER-STATIC-PLACE, Dec 25 2026): GEN
died at verify composition, B001 | LLM / B007 | Google / B007 | Amber
spill err ~3.5-3.8 at every proof frame. Those three are the only
assets members parented to static-set objects; extraction deleted the
set copies without re-parenting onto the linked set (the Unit 1
session1_extract precedent), so the library held them parentless with
their small local loc, and the built scene placed them at the origin
instead of on the CRT. Name census alone cannot see that: the gate
has to read each member's parent (and rest basis) from the library
file. Same session: Oswald did not resolve -- extraction set font
filepaths relative to the OPEN file (FIX1), so save remapped them to
a missing unit2-ravi-v1 path; the gate has to read every VFont
filepath in every linked library and resolve it before admission.
"""
import os
import re
import struct
import subprocess

_CODES = {b'OB\x00\x00': 'objects', b'MA\x00\x00': 'materials',
          b'GR\x00\x00': 'collections', b'NT\x00\x00': 'node_groups'}   # NT: KIT-WIRE-ARROW-LAYER (grid asset node groups)
_ZSTD_MAGIC = bytes([0x28, 0xB5, 0x2F, 0xFD])


def _read(path):
    if not isinstance(path, str) or not path or not os.path.isfile(path):
        raise ValueError('blend census: library file missing: %r' % (path,))
    with open(path, 'rb') as fh:
        raw = fh.read()
    if raw[:4] == _ZSTD_MAGIC:
        try:
            # Decompress the bytes already read, never the path: the zstd
            # CLI refuses a symlinked input file ("is a symbolic link,
            # ignoring", rc 1), and the CI snapshot symlinks every .blend
            # input (kit/ci_snapshot.py), so a path invocation made every
            # census in a snapshot fail and dryrun seeding read as an
            # empty library (U3-PREFLIGHT-SELFTEST-FAIL, Dec 26 2026).
            raw = subprocess.check_output(['zstd', '-dc'], input=raw,
                                          stderr=subprocess.STDOUT)
        except Exception as e:
            raise ValueError('blend census: zstd decompress failed for %s: %s'
                             % (path, e))
    if raw[:7] != b'BLENDER' or len(raw) < 12:
        raise ValueError('blend census: not a .blend file: %s' % path)
    return raw


def _sdna(raw, blocks, ps, endian, path):
    """(structs, sidx, tlen, types) from the DNA1 block; fail closed."""
    dna = [b for b in blocks if b[0] == b'DNA1']
    if len(dna) != 1:
        raise ValueError('blend census: %d DNA1 blocks in %s' % (len(dna), path))
    o = dna[0][3]
    end = o + dna[0][1]

    def need(cond, what):
        if not cond:
            raise ValueError('blend census: malformed SDNA (%s) in %s'
                             % (what, path))

    base = o

    def align(x):
        # SDNA sections pad to 4-byte alignment relative to the DNA1
        # block data start, not the file start (u3_props.blend DNA1
        # data at file offset 2 mod 4: absolute alignment overshoots
        # the TYPE tag by 2 bytes and the census refuses a good file).
        return base + ((x - base + 3) & ~3)

    def strs(o, tag):
        need(raw[o:o + 4] == tag, tag)
        o += 4
        need(o + 4 <= end, tag)
        n, = struct.unpack(endian + 'i', raw[o:o + 4])
        o += 4
        need(0 <= n <= 100000, tag)
        out = []
        for _ in range(n):
            j = raw.find(b'\0', o, end)
            need(j >= 0, tag)
            out.append(raw[o:j].decode('utf-8', 'replace'))
            o = j + 1
        return out, align(o)

    need(raw[o:o + 4] == b'SDNA', 'SDNA')
    o += 4
    names, o = strs(o, b'NAME')
    types, o = strs(o, b'TYPE')
    need(raw[o:o + 4] == b'TLEN', 'TLEN')
    o += 4
    need(o + 2 * len(types) <= end, 'TLEN')
    tlen = list(struct.unpack(endian + '%dh' % len(types),
                               raw[o:o + 2 * len(types)]))
    o = align(o + 2 * len(types))
    need(raw[o:o + 4] == b'STRC', 'STRC')
    o += 4
    need(o + 4 <= end, 'STRC')
    ns, = struct.unpack(endian + 'i', raw[o:o + 4])
    o += 4
    need(0 <= ns <= 100000, 'STRC')
    structs, sidx = [], {}
    for i in range(ns):
        need(o + 4 <= end, 'STRC entry')
        t, nf = struct.unpack(endian + 'hh', raw[o:o + 4])
        o += 4
        need(0 <= t < len(types) and 0 <= nf <= 10000, 'STRC entry')
        fields, off = [], 0
        for _ in range(nf):
            need(o + 4 <= end, 'STRC field')
            ft, fn = struct.unpack(endian + 'hh', raw[o:o + 4])
            o += 4
            need(0 <= ft < len(types) and 0 <= fn < len(names), 'STRC field')
            name = names[fn]
            dims = [int(x) for x in re.findall(r'\[(\d+)\]', name)]
            n = 1
            for d in dims:
                n *= d
            isptr = name.startswith('*') or name.startswith('(*')
            size = (ps if isptr else tlen[ft]) * n
            base = re.sub(r'\[.*', '', name).lstrip('*') \
                .replace('(', '').replace(')', '')
            fields.append(dict(type=types[ft], name=name, base=base,
                               off=off, size=size, ptr=isptr, dims=dims))
            off += size
        structs.append((types[t], fields))
        sidx[types[t]] = i
    return structs, sidx, tlen, types


def census(path):
    """{'objects': [names], 'materials': [names], 'collections': [names],
    'object_parents': [{'name', 'parent', 'parent_library', 'loc',
    'rot', 'size', 'parentinv'}], 'fonts': [{'name', 'filepath',
    'packed'}], 'libraries': [{'name', 'filepath'}]} for the .blend at
    path, duplicates kept (exactly-once is the caller's assert).
    'parent' is the parent object's name or None; 'parent_library' is
    the filepath of the library the parent is linked from, or None for
    a local parent. Raises ValueError naming the file on any
    unreadable shape."""
    raw = _read(path)
    ps = 8 if raw[7:8] == b'-' else 4
    endian = '<' if raw[8:9] == b'v' else '>'
    hs = 16 + ps
    out = dict(objects=[], materials=[], collections=[], node_groups=[],
               object_parents=[], fonts=[], libraries=[])
    blocks = []          # (code, len, ptr, data_off, sdna, cnt)
    off = 12
    while off + hs <= len(raw):
        code = raw[off:off + 4]
        ln, = struct.unpack(endian + 'i', raw[off + 4:off + 8])
        ptr, = struct.unpack(endian + ('Q' if ps == 8 else 'I'),
                             raw[off + 8:off + 8 + ps])
        sdna, cnt = struct.unpack(endian + 'ii', raw[off + 8 + ps:off + hs])
        if ln < 0 or cnt < 0 or off + hs + ln > len(raw):
            raise ValueError('blend census: corrupt block %r in %s' % (code, path))
        blocks.append((code, ln, ptr, off + hs, sdna, cnt))
        if code in _CODES and cnt:
            if ln % cnt:
                raise ValueError('blend census: block %r size %d not divisible '
                                 'by count %d in %s' % (code, ln, cnt, path))
            sz = ln // cnt
            for k in range(cnt):
                at = off + hs + k * sz
                if sz < 42:
                    raise ValueError('blend census: %s block too small in %s'
                                     % (_CODES[code], path))
                end = raw.find(b'\0', at + 40, at + sz)
                if end < 0:
                    raise ValueError('blend census: unterminated ID name in %s'
                                     % path)
                name = raw[at + 40:end].decode('utf-8', 'replace')
                out[_CODES[code]].append(name[2:])
        if code == b'ENDB':
            break
        off += hs + ln
    else:
        raise ValueError('blend census: no ENDB block in %s (truncated?)' % path)
    if not blocks or blocks[-1][0] != b'ENDB':
        raise ValueError('blend census: no ENDB block in %s (truncated?)' % path)

    structs, sidx, tlen, types = _sdna(raw, blocks, ps, endian, path)

    def field(sname, fname):
        if sname not in sidx:
            raise ValueError('blend census: no %s struct in %s' % (sname, path))
        for f in structs[sidx[sname]][1]:
            if f['base'] == fname:
                return f
        raise ValueError('blend census: %s.%s missing in %s'
                         % (sname, fname, path))

    def cstr(at, limit):
        end = raw.find(b'\0', at, limit)
        if end < 0:
            raise ValueError('blend census: unterminated string in %s' % path)
        return raw[at:end].decode('utf-8', 'replace')

    def rd_ptr(at):
        return struct.unpack(endian + ('Q' if ps == 8 else 'I'),
                             raw[at:at + ps])[0]

    def of_struct(sname):
        if sname not in sidx:
            raise ValueError('blend census: no %s struct in %s' % (sname, path))
        i = sidx[sname]
        sz = tlen[types.index(sname)]
        for code, ln, ptr, data, sdna, cnt in blocks:
            if sdna == i and code != b'DNA1':
                if ln < cnt * sz:
                    raise ValueError('blend census: %s block too small in %s'
                                     % (sname, path))
                for k in range(cnt):
                    yield data + k * sz

    id_name = field('ID', 'name')
    id_lib = field('ID', 'lib')

    # Libraries: name[1024] after the ID is the filepath (VFont likewise).
    lib_by_ptr = {}
    for code, ln, ptr, data, sdna, cnt in blocks:
        if sdna == sidx.get('Library') and code != b'DNA1':
            sz = tlen[types.index('Library')]
            fp = field('Library', 'name')
            for k in range(cnt):
                at = data + k * sz
                entry = dict(name=cstr(at + id_name['off'],
                                       at + id_name['off'] + 66)[2:],
                             filepath=cstr(at + fp['off'],
                                           at + fp['off'] + fp['size']))
                out['libraries'].append(entry)
                lib_by_ptr[ptr + k * sz] = entry

    # Every ID block (local full struct or linked ID placeholder) by its
    # old pointer, so an Object.parent pointer resolves to a name and,
    # for a linked parent, its library.
    id_by_ptr = {}
    for code, ln, ptr, data, sdna, cnt in blocks:
        if code == b'DNA1' or not cnt or ln < 42:
            continue
        if sdna >= len(structs) or not structs[sdna][1] \
                or structs[sdna][1][0]['type'] != 'ID' \
                and structs[sdna][0] != 'ID':
            continue  # not an ID datablock (DATA/anim/etc. blocks)
        sz = ln // cnt if ln % cnt == 0 else None
        if sz is None or sz < 42:
            continue
        for k in range(cnt):
            at = data + k * sz
            name = cstr(at + id_name['off'], at + min(sz, id_name['off'] + 66))
            if len(name) < 2:
                continue
            lib_ptr = rd_ptr(at + id_lib['off'])
            id_by_ptr[ptr + k * sz] = dict(
                name=name[2:], code=code,
                library=(lib_by_ptr.get(lib_ptr) or {}).get('filepath')
                if lib_ptr else None)

    par = field('Object', 'parent')
    basis = {f: field('Object', f) for f in ('loc', 'rot', 'size', 'parentinv')}
    for at in of_struct('Object'):
        name = cstr(at + id_name['off'], at + id_name['off'] + 66)[2:]
        pp = rd_ptr(at + par['off'])
        if pp:
            hit = id_by_ptr.get(pp)
            if hit is None:
                raise ValueError('blend census: object %r parent pointer '
                                 'unresolvable in %s' % (name, path))
            parent, parent_library = hit['name'], hit['library']
        else:
            parent, parent_library = None, None
        entry = dict(name=name, parent=parent,
                     parent_library=parent_library)
        for f in ('loc', 'rot', 'size'):
            entry[f] = list(struct.unpack(
                endian + 'fff', raw[at + basis[f]['off']:
                                    at + basis[f]['off'] + 12]))
        entry['parentinv'] = list(struct.unpack(
            endian + '16f', raw[at + basis['parentinv']['off']:
                                at + basis['parentinv']['off'] + 64]))
        out['object_parents'].append(entry)

    # Node-group interface sockets (KIT-WIRE-ARROW-LAYER): {group: [{name, identifier, in_out, socket_type}]}, read
    # from bNodeTree.tree_interface.root_panel.items_array (panels recursed), so a dry run of a builder that sets
    # modifier inputs by socket identifier (grid_asset.place) checks the names the linked file really has.
    out['node_group_sockets'] = {}
    if 'bNodeTree' in sidx and 'bNodeTreeInterfacePanel' in sidx:
        by_ptr = sorted((ptr, data, ln) for code, ln, ptr, data, sdna, cnt in blocks if ln)

        def deref(p):
            # old pointers may aim inside a block (arrays/strings), not only at its start
            if not p:
                return None
            import bisect
            i = bisect.bisect_right(by_ptr, (p, 1 << 62, 0)) - 1
            if i >= 0:
                bptr, data, ln = by_ptr[i]
                if bptr <= p < bptr + ln:
                    return data + (p - bptr), ln - (p - bptr)
            raise ValueError('blend census: node interface pointer unresolvable in %s' % path)

        def cstr_ptr(p):
            hit = deref(p)
            return None if hit is None else cstr(hit[0], hit[0] + hit[1])

        ti = field('bNodeTree', 'tree_interface')['off'] + field('bNodeTreeInterface', 'root_panel')['off']
        P = {f: field('bNodeTreeInterfacePanel', f)['off'] for f in ('items_array', 'items_num')}
        S = {f: field('bNodeTreeInterfaceSocket', f)['off'] for f in ('name', 'socket_type', 'flag', 'identifier')}
        it_type = field('bNodeTreeInterfaceItem', 'item_type')['off']

        def panel_items(at, depth=0):
            if depth > 32:
                raise ValueError('blend census: node interface panels nest too deep in %s' % path)
            n, = struct.unpack(endian + 'i', raw[at + P['items_num']:at + P['items_num'] + 4])
            if n <= 0:
                return []   # empty panel: items_array may hold a stale pointer, never dereference it
            arr = deref(rd_ptr(at + P['items_array']))
            socks = []
            for k in range(n if arr else 0):
                item = deref(rd_ptr(arr[0] + k * ps))[0]
                kind = raw[item + it_type]
                if kind == 0:                                   # panel (root panel item_type is 0; sockets are 1)
                    socks += panel_items(item, depth + 1)
                    continue
                if kind != 1:
                    raise ValueError('blend census: unknown node interface item_type %d in %s' % (kind, path))
                flag, = struct.unpack(endian + 'i', raw[item + S['flag']:item + S['flag'] + 4])
                socks.append(dict(name=cstr_ptr(rd_ptr(item + S['name'])),
                                  identifier=cstr_ptr(rd_ptr(item + S['identifier'])),
                                  socket_type=cstr_ptr(rd_ptr(item + S['socket_type'])),
                                  in_out='INPUT' if flag & 1 else ('OUTPUT' if flag & 2 else None)))
            return socks
        for at in of_struct('bNodeTree'):
            name = cstr(at + id_name['off'], at + id_name['off'] + 66)[2:]
            out['node_group_sockets'][name] = panel_items(at + ti)

    # Collection membership (KIT-WIRE-ARROW-LAYER): {collection: [member object names]} from Collection.gobject,
    # so a linked collection's all_objects in a dry run holds what the file holds (grid_asset.place reads
    # linked['GridAsset'].all_objects[0].active_material).
    out['collection_members'] = {}
    if 'Collection' in sidx and 'CollectionObject' in sidx:
        go = field('Collection', 'gobject')['off'] + field('ListBase', 'first')['off']
        co_next = field('CollectionObject', 'next')['off']
        co_ob = field('CollectionObject', 'ob')['off']
        block_at = {ptr: data for code, ln, ptr, data, sdna, cnt in blocks}
        for at in of_struct('Collection'):
            name = cstr(at + id_name['off'], at + id_name['off'] + 66)[2:]
            members, p, guard = [], rd_ptr(at + go), 0
            while p:
                guard += 1
                if guard > 100000 or p not in block_at:
                    raise ValueError('blend census: collection %r member list unresolvable in %s' % (name, path))
                node = block_at[p]
                ob = id_by_ptr.get(rd_ptr(node + co_ob))
                if ob is None:
                    raise ValueError('blend census: collection %r member object unresolvable in %s' % (name, path))
                members.append(ob['name'])
                p = rd_ptr(node + co_next)
            out['collection_members'][name] = members

    fp = field('VFont', 'name')
    pk = field('VFont', 'packedfile')
    for at in of_struct('VFont'):
        out['fonts'].append(dict(
            name=cstr(at + id_name['off'], at + id_name['off'] + 66)[2:],
            filepath=cstr(at + fp['off'], at + fp['off'] + fp['size']),
            packed=bool(rd_ptr(at + pk['off']))))
    return out


def material_node_trees(path):
    """{material name: [tree, ...]} for every Material ID in the .blend
    at path (duplicates kept as separate entries; exactly-once is the
    caller's assert). Each tree: {'library': filepath or None,
    'nodes': {node name: {'idname', 'custom1', 'attr_name',
    'attr_type'}}, 'inputs': {(node name, input index):
    {'name', 'idname', 'default', 'from'}}}. 'default' is the socket's
    stored default (float, or list of floats for vector/colour, or
    None when the socket carries no numeric default); 'from' is
    (from-node name, from-output index) or None when unlinked.
    'attr_name'/'attr_type' are read only for ShaderNodeAttribute
    (NodeShaderAttribute storage: name[256] then attribute_type int;
    3 = VIEW_LAYER), else None. A linked material (library set) has
    nodes/inputs None: its tree lives in its own library file, census
    that file. Raises ValueError naming the file on any unreadable
    shape -- a census that cannot be read must never read as a library
    whose look setups are prepared (KIT-LOOK-NODE-CENSUS: the dry run
    models prepared Combine Color exposure from spec groups and cannot
    see a library that lost it; this reads the real node tree)."""
    raw = _read(path)
    ps = 8 if raw[7:8] == b'-' else 4
    endian = '<' if raw[8:9] == b'v' else '>'
    hs = 16 + ps
    blocks = []
    off = 12
    while off + hs <= len(raw):
        code = raw[off:off + 4]
        ln, = struct.unpack(endian + 'i', raw[off + 4:off + 8])
        ptr, = struct.unpack(endian + ('Q' if ps == 8 else 'I'),
                             raw[off + 8:off + 8 + ps])
        sdna, cnt = struct.unpack(endian + 'ii', raw[off + 8 + ps:off + hs])
        if ln < 0 or cnt < 0 or off + hs + ln > len(raw):
            raise ValueError('blend census: corrupt block %r in %s' % (code, path))
        blocks.append((code, ln, ptr, off + hs, sdna, cnt))
        if code == b'ENDB':
            break
        off += hs + ln
    else:
        raise ValueError('blend census: no ENDB block in %s (truncated?)' % path)
    if not blocks or blocks[-1][0] != b'ENDB':
        raise ValueError('blend census: no ENDB block in %s (truncated?)' % path)
    structs, sidx, tlen, types = _sdna(raw, blocks, ps, endian, path)
    by_ptr = {}
    for code, ln, ptr, data, sdna, cnt in blocks:
        if ln:
            by_ptr[ptr] = (data, ln, sdna, cnt)

    def field(sname, fname):
        if sname not in sidx:
            raise ValueError('blend census: no %s struct in %s' % (sname, path))
        for f in structs[sidx[sname]][1]:
            if f['base'] == fname:
                return f
        raise ValueError('blend census: %s.%s missing in %s' % (sname, fname, path))

    def cstr(at, limit):
        end = raw.find(b'\0', at, limit)
        if end < 0 or end > len(raw):
            raise ValueError('blend census: unterminated string in %s' % path)
        return raw[at:end].decode('utf-8', 'replace')

    def rd_ptr(at):
        return struct.unpack(endian + ('Q' if ps == 8 else 'I'), raw[at:at + ps])[0]

    def deref(p, what):
        hit = by_ptr.get(p)
        if hit is None:
            raise ValueError('blend census: %s pointer unresolvable in %s' % (what, path))
        return hit[0]

    def listbase(at, sname, fname, item):
        nxt = field(item, 'next')['off']
        p = rd_ptr(at + field(sname, fname)['off'] + field('ListBase', 'first')['off'])
        seen = set()
        while p:
            if p in seen or len(seen) > 100000:
                raise ValueError('blend census: %s.%s list cycles in %s' % (sname, fname, path))
            seen.add(p)
            d = deref(p, '%s.%s item' % (sname, fname))
            yield p, d
            p = rd_ptr(d + nxt)

    id_name = field('ID', 'name')['off']
    id_lib = field('ID', 'lib')['off']
    lib_fp = field('Library', 'name')
    lib_by_ptr = {}
    for code, ln, ptr, data, sdna, cnt in blocks:
        if sdna == sidx.get('Library') and code != b'DNA1' and cnt:
            sz = tlen[types.index('Library')]
            for k in range(cnt):
                at = data + k * sz
                lib_by_ptr[ptr + k * sz] = cstr(at + lib_fp['off'],
                                                 at + lib_fp['off'] + lib_fp['size'])
    F = {(s, f): field(s, f)['off'] for s, f in (
        ('Material', 'nodetree'), ('bNode', 'name'), ('bNode', 'idname'),
        ('bNode', 'custom1'), ('bNode', 'storage'), ('bNodeSocket', 'name'),
        ('bNodeSocket', 'idname'), ('bNodeSocket', 'default_value'),
        ('bNodeLink', 'fromnode'), ('bNodeLink', 'fromsock'),
        ('bNodeLink', 'tonode'), ('bNodeLink', 'tosock'))}

    def socket_default(sock_at):
        p = rd_ptr(sock_at + F[('bNodeSocket', 'default_value')])
        if not p:
            return None
        hit = by_ptr.get(p)
        if hit is None:
            raise ValueError('blend census: socket default pointer unresolvable in %s' % path)
        data, ln, sdna, cnt = hit
        sname = structs[sdna][0] if sdna < len(structs) else None
        if sname not in ('bNodeSocketValueFloat', 'bNodeSocketValueVector',
                         'bNodeSocketValueRGBA', 'bNodeSocketValueInt',
                         'bNodeSocketValueBoolean'):
            return None
        vf = field(sname, 'value')
        n = vf['dims'][0] if vf['dims'] else 1
        fmt = endian + ('%di' % n if sname.endswith(('Int', 'Boolean')) else '%df' % n)
        vals = list(struct.unpack(fmt, raw[data + vf['off']:data + vf['off'] + struct.calcsize(fmt)]))
        return vals[0] if n == 1 else vals

    out = {}
    mat_sz = tlen[types.index('Material')] if 'Material' in types else None
    for code, ln, ptr, data, sdna, cnt in blocks:
        if code != b'MA\0\0' or not cnt:
            continue
        if mat_sz is None or ln < cnt * mat_sz:
            raise ValueError('blend census: Material block too small in %s' % path)
        for k in range(cnt):
            at = data + k * mat_sz
            name = cstr(at + id_name, at + id_name + 66)[2:]
            lib_ptr = rd_ptr(at + id_lib)
            tree = dict(library=lib_by_ptr.get(lib_ptr) if lib_ptr else None,
                        nodes=None, inputs=None)
            out.setdefault(name, []).append(tree)
            if lib_ptr:
                continue
            nt_ptr = rd_ptr(at + F[('Material', 'nodetree')])
            if not nt_ptr:
                tree['nodes'], tree['inputs'] = {}, {}
                continue
            nt = deref(nt_ptr, 'material %r nodetree' % name)
            nodes, inputs, sock_at = {}, {}, {}
            for node_ptr, nd in listbase(nt, 'bNodeTree', 'nodes', 'bNode'):
                nname = cstr(nd + F[('bNode', 'name')], nd + F[('bNode', 'name')] + 64)
                if nname in nodes:
                    raise ValueError('blend census: material %r has two nodes named %r in %s'
                                     % (name, nname, path))
                idname = cstr(nd + F[('bNode', 'idname')], nd + F[('bNode', 'idname')] + 64)
                attr_name = attr_type = None
                if idname == 'ShaderNodeAttribute':
                    stor = deref(rd_ptr(nd + F[('bNode', 'storage')]),
                                 'attribute node %r storage' % nname)
                    attr_name = cstr(stor, stor + 256)
                    attr_type, = struct.unpack(endian + 'i', raw[stor + 256:stor + 260])
                nodes[nname] = dict(
                    idname=idname,
                    custom1=struct.unpack(endian + 'h',
                                          raw[nd + F[('bNode', 'custom1')]:
                                              nd + F[('bNode', 'custom1')] + 2])[0],
                    attr_name=attr_name, attr_type=attr_type)
                for side in ('inputs', 'outputs'):
                    for idx, (sp, sd) in enumerate(listbase(nd, 'bNode', side, 'bNodeSocket')):
                        sock_at[sp] = (nname, side, idx)
                        if side == 'inputs':
                            inputs[(nname, idx)] = dict(
                                name=cstr(sd + F[('bNodeSocket', 'name')],
                                          sd + F[('bNodeSocket', 'name')] + 64),
                                idname=cstr(sd + F[('bNodeSocket', 'idname')],
                                            sd + F[('bNodeSocket', 'idname')] + 64),
                                default=socket_default(sd), **{'from': None})
            for _lp, ld in listbase(nt, 'bNodeTree', 'links', 'bNodeLink'):
                to = sock_at.get(rd_ptr(ld + F[('bNodeLink', 'tosock')]))
                frm = sock_at.get(rd_ptr(ld + F[('bNodeLink', 'fromsock')]))
                if to is None or frm is None or to[1] != 'inputs' or frm[1] != 'outputs':
                    raise ValueError('blend census: material %r has a link to an unknown '
                                     'socket in %s' % (name, path))
                slot = inputs[(to[0], to[2])]
                if slot['from'] is not None:
                    raise ValueError('blend census: material %r input %r[%d] linked twice in %s'
                                     % (name, to[0], to[2], path))
                slot['from'] = (frm[0], frm[2])
            tree['nodes'], tree['inputs'] = nodes, inputs
    return out
