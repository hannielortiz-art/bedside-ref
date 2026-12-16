#!/usr/bin/env python3
"""Build 5, iOS wrapper: haptics switch in native.js, page color behind the bars in CapacitorView.swift.
usage: python3 apply_ios.py <bedside-ref-ios dir>.  Checks base md5s and exact counts; writes nothing unless all pass."""
import sys, os, hashlib
root = sys.argv[1]
md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
F = {
 'native/native.js': ('af6d27b609f3ea1c050f83c63db77613', [
  ("  const tap = () => { try { BN && BN.impact({ style: 'light' }); } catch (e) {} };",
   "  const hapOn = () => { try { return (JSON.parse(localStorage.getItem('bref.settings') || '{}') || {}).hap !== 'off'; } catch (e) { return true; } };\n"
   "  const tap = () => { try { hapOn() && BN && BN.impact({ style: 'light' }); } catch (e) {} };"),
  ("  const tick = () => { try { BN && BN.selection(); } catch (e) {} };",
   "  const tick = () => { try { hapOn() && BN && BN.selection(); } catch (e) {} };"),
  ("  const done = () => { try { BN && BN.notify({ type: 'success' }); } catch (e) {} };",
   "  const done = () => { try { hapOn() && BN && BN.notify({ type: 'success' }); } catch (e) {} };"),
 ]),
 'ios/App/App/CapacitorView.swift': ('5e32a8beef4df6b4ca771f27f13398ae', [
  ("        let red = UIColor(red: 0x8c / 255.0, green: 0x2f / 255.0, blue: 0x3f / 255.0, alpha: 1)",
   "        let red = UIColor { t in t.userInterfaceStyle == .dark ? UIColor(red: 0x14 / 255.0, green: 0x16 / 255.0, blue: 0x18 / 255.0, alpha: 1) : UIColor(red: 0xfb / 255.0, green: 0xf7 / 255.0, blue: 0xf2 / 255.0, alpha: 1) }   // B5 lighter bars: page color behind the bars and on overscroll"),
 ]),
}
out = {}
for rel, (base, reps) in F.items():
    s = open(os.path.join(root, rel), encoding='utf-8').read()
    assert md5(s) == base, (rel, md5(s), 'expected', base)
    for a, b in reps:
        assert s.count(a) == 1, (rel, s.count(a), a[:60])
        s = s.replace(a, b)
    out[rel] = s
for rel, s in out.items():
    open(os.path.join(root, rel), 'w', encoding='utf-8').write(s)
    print(md5(s), rel)
