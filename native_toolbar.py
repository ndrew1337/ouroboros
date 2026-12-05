"""Capture only the synthetic native proof fixture's own toolbar, never the display."""
import os,sys,runpy
from pathlib import Path
repo=Path.cwd();sys.path.insert(0,str(repo));sys.path.insert(0,str(repo/'scripts'))
import mac_remote_view_fixture as fixture
orig=fixture._check_native_window

def observe(window, rv, url, hits, proofs):
    class WithFrame:
        def get(self, *args, **kwargs):
            value=proofs.get(*args,**kwargs)
            def capture():
                import AppKit
                bar=rv._bar
                assert bar.window() == window.native and not bar.isHiddenOrHasHiddenAncestor()
                r=bar.bounds(); rep=bar.bitmapImageRepForCachingDisplayInRect_(r)
                bar.cacheDisplayInRect_toBitmapImageRep_(r,rep)
                png=rep.representationUsingType_properties_(AppKit.NSBitmapImageFileTypePNG,{})
                out=Path(os.environ['PR_IMAGE_OUTPUT'])/'projects-native-toolbar.png';out.write_bytes(bytes(png));print('Synthetic native toolbar:',int(r.size.width),int(r.size.height),len(bytes(png)))
            fixture.lrv._run_on_main(capture)
            return value
    return orig(window,rv,url,hits,WithFrame())
fixture._check_native_window=observe
raise SystemExit(fixture.main(['--check-window']))
