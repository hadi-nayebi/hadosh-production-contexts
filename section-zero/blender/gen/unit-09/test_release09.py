"""Private delivery safeguards with generated files. No project media required."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys

import release09 as rel


class Package(unittest.TestCase):
    def test_source_snapshot(self):
        self.assertEqual(len(rel.pinned_inputs(rel.ROOT/'filmwork')),41)
        for k in rel.CODES:
            self.assertTrue(rel.local(rel.ROOT,k).stat().st_size,k)
        # Every builder and audio module that goes into scene['build'] travels.
        for p in (rel.ROOT/'filmwork').rglob('*.py'):
            if not p.name.startswith('test_'):
                self.assertIn(p.relative_to(rel.ROOT).as_posix(),rel.CODES)

    def test_player_asset(self):
        import base64
        from filmwork.audio import mix09
        data=bytes(range(256))
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            player=root/'player.html'
            entry=b'"assets/audio/workshop-underscore.mp3":["audio/mpeg","'+base64.b64encode(data)+b'"]'
            player.write_bytes(b'<script>'+entry+b'</script>')
            with self.assertRaisesRegex(ValueError,'Wrong embedded'):
                mix09.original(player,root)
            self.assertFalse((root/'workshop-underscore.mp3').exists())
            with patch.object(mix09,'SCORE_SHA',mix09.sha256(data).hexdigest()):
                self.assertEqual(mix09.original(player,root).read_bytes(),data)
                player.write_bytes(entry+b','+entry)
                with self.assertRaisesRegex(ValueError,'exactly one'):
                    mix09.original(player,root)
                player.write_bytes(entry[:-2])
                with self.assertRaisesRegex(ValueError,'Truncated'):
                    mix09.original(player,root)

    def test_takes(self):
        ids=['B083','B083.1','B084','B085','B085.1','B086']+['B086.'+str(i) for i in range(1,7)]
        rows=[dict(id=k,text='test',file='takes/'+k+'.wav') for k in ids]
        rows[4]=dict(id='B085.1',text=None)
        t=dict(cues=rows,performance='measured')
        self.assertEqual(len(rel.take_files(t)),17)
        with self.assertRaises(ValueError):
            rel.take_files(dict(t,study_only=True))
        rows[6]['file']='../private.wav'
        with self.assertRaises(ValueError):
            rel.take_files(t)

    def test_stage_isolation(self):
        sys.path.insert(0,str(rel.ROOT/'filmwork/audio'))
        import test_ingest09
        t=test_ingest09.IngestTests('test_round_trip_and_clock')
        t.setUp()
        self.addCleanup(t.doCleanups)
        t.run_stage()
        work=t.base/'clean copy'
        original=t.base/'earlier'
        original.mkdir()
        (original/'old mix.wav').write_bytes(b'old')
        (original/'filmwork').mkdir()
        (original/'filmwork/test.blend').write_bytes(b'unused mock')
        mock={'test.blend':rel.digest(original/'filmwork/test.blend')}
        # Test staging and reconstruction with one test dependency. The real
        # production manifest is checked unmodified in test_source_snapshot.
        with patch.object(rel,'pinned_inputs',return_value=mock),patch('preflight09.pinned_inputs',return_value=mock):
            rel.stage(original,t.out,work,'a'*40)
            self.assertTrue((work/'Unit-09.srt').exists())
            self.assertTrue((work/'filmwork/audio/takes/B086.6.wav').is_file())
            self.assertFalse((work/'private').exists())
            self.assertFalse((work/'old mix.wav').exists())
            self.assertFalse((work/'filmwork/audio/Unit-09.wav').exists())
            self.assertEqual(rel.read(work/'source09.json')['revision'],'a'*40)
            with self.assertRaises(ValueError):
                rel.stage(original,t.out,work,'b'*40)
            (original/'filmwork/test.blend').write_bytes(b'different')
            with self.assertRaisesRegex(ValueError,'changed shared'):
                rel.stage(original,t.out,t.base/'other','b'*40)
            self.assertFalse((t.base/'other').exists())

    def test_movie_receipts(self):
        n=2764
        total=n+22106
        assembly=dict(inputs={'revision':1},frames=n,settings={'SIZE':100},
                      films={rel.FILMS[k]:v*64 for k,v in zip(('unit','bridge','master'),'abc')})
        assembly.update(previous_sha256='e'*64,lead_sound_sha256='f'*64)
        pictures=dict(unit_sha256='a'*64,bridge_sha256='b'*64,master_sha256='c'*64,
                      prior_frames_verified=22106,unit_frames_verified=n,
                      joined_frames_verified=total,bridge_identical_suffix=True)
        audio=dict(output_sha256='c'*64,packet_identity_verified=True,pcm_identity_verified=True,frames=total)
        audio.update(source_sha256='e'*64,bridge_sha256='f'*64)
        review=dict(master_sha256='c'*64,review_sha256='d'*64,frames=total,stereo_samples=1600*total)
        def check():
            return rel.summaries(n,assembly,pictures,audio,review,{'revision':1})
        self.assertEqual([r['frames'] for r in check()],[n,n+360,total,total])
        for report,k,v in [(review,'master_sha256','f'*64),(pictures,'bridge_sha256','e'*64),
                           (pictures,'unit_sha256','c'*64),(review,'stereo_samples',total*1600-1),
                           (assembly,'inputs',{}),(audio,'packet_identity_verified',False),
                           (audio,'source_sha256','f'*64),(assembly,'lead_sound_sha256','a'*64)]:
            original=report[k]
            report[k]=v
            with self.assertRaises(ValueError):
                check()
            report[k]=original

    def test_relocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            src,stage,archive,copy=p/'working',p/'stage',p/'a.zip',p/'moved'
            src.mkdir()
            stage.mkdir()
            (src/'present.py').write_text('test')
            (src/'private.wav').write_bytes(b'leave out')
            (src/'link').symlink_to(src/'private.wav')
            with self.assertRaises(ValueError):
                rel.clone(src,stage,['link'])
            rel.clone(src,stage,['present.py'])
            names=rel.seal(stage,archive)
            rel.extract(archive,names,copy)
            self.assertEqual(rel.checked_files(copy),{'present.py'})
            self.assertFalse((copy/'private.wav').exists())
            old=(copy/'SHA256SUMS').read_text()
            for extra in ['../outside','/outside','zzz/../present.py','present.py']:
                (copy/'SHA256SUMS').write_text(old+'0'*64+'  '+extra+'\n')
                with self.assertRaises(ValueError):
                    rel.checked_files(copy)
            (copy/'SHA256SUMS').write_text(old)
            (copy/'wrong').write_bytes(b'old film')
            with self.assertRaises(ValueError):
                rel.checked_files(copy)
            (copy/'wrong').unlink()
            (copy/'present.py').write_bytes(b'changed')
            with self.assertRaises(ValueError):
                rel.checked_files(copy)
            (copy/'present.py').unlink()
            (copy/'present.py').symlink_to(src/'present.py')
            with self.assertRaises(ValueError):
                rel.checked_files(copy)


if __name__=='__main__':
    unittest.main()
