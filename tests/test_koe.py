import datetime as dt
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo
import koe

class KoeTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.c=koe.DEFAULTS.copy(); self.c['timezone']='Europe/Paris'
        self.reference=dt.datetime(2026,12,30,12,tzinfo=ZoneInfo('Europe/Paris'))
        for name in ('DATA_DIR','CONFIG_DIR','STATE_DIR'):
            p=patch.object(koe,name,Path(self.temp.name)/name); p.start(); self.addCleanup(p.stop)
    def test_deadline(self):
        result=koe.fallback('Okay, rapport APAC rendu 11 janvier 2027 minuit',self.c,self.reference)[0]
        self.assertEqual(result['kind'],'deadline'); self.assertEqual(result['due'],'2027-01-11T23:59:00+01:00'); self.assertTrue(result['uncertainty'])
    def test_split(self):
        result=koe.fallback('Email professor tomorrow. Also buy groceries tonight',self.c,self.reference)
        self.assertEqual(len(result),2); self.assertIn('2026-12-31',result[0]['due'])
    def test_note(self):
        self.assertIsNone(koe.fallback('Office B204',self.c,self.reference)[0]['due'])
    def test_lifecycle(self):
        with patch.object(koe,'now',return_value=self.reference),patch.object(koe,'notify',return_value=True):
            koe.save('Remind me to email professor today',self.c)
            row=koe.list_items(self.c)[0]; self.assertEqual(row['status'],'open')
            koe.tick(self.c); self.assertEqual(koe.list_items(self.c)[0]['notified'],1)
            koe.complete(row['id']); self.assertEqual(koe.list_items(self.c),[])
            self.assertEqual(koe.list_items(self.c,True)[0]['status'],'done')
    def test_retry_notification(self):
        with patch.object(koe,'now',return_value=self.reference),patch.object(koe,'notify',return_value=False):
            koe.save('Remind me to email professor today',self.c); koe.tick(self.c)
            self.assertEqual(koe.list_items(self.c)[0]['notified'],0)
    def test_atomic_validation(self):
        with patch.object(koe,'extract',return_value=[{'title':'Valid','kind':'task'},{'title':'bad','kind':'event','due':'2027-01-01'}]):
            with self.assertRaises(ValueError): koe.save('test',self.c)
        self.assertEqual(koe.list_items(self.c),[])
if __name__=='__main__': unittest.main()
