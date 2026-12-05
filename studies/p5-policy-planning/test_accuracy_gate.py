"""Fabricated witnesses that failed or changed calibration cannot launch science."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
import accuracy_gate

class Gate(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        pins={}
        for name in accuracy_gate.REQUIRED_SOURCES:
            (self.root/name).write_text('fabricated source')
            pins[name]=accuracy_gate.digest(self.root/name)
        self.plan={'state_order':[{'observed_count':count,'model':model} for count in [6,12,18] for model in ['composition','near']],
            'production_fantasies':64,'nomination_fantasies':512,'validation_fantasies':4096,
            'maximum_reference_minus_production_loss_upper':.01}
        self.write('NUMERICAL_SCREEN.json',self.plan)
        self.result={'completed':True,'all_numerical_checks_pass':True,'stopped_on_first_failure':False,
            'scientific_fields_generated':0,'plan':self.plan,'plan_sha256':accuracy_gate.digest(self.root/'NUMERICAL_SCREEN.json'),
            'implementation_sha256_before':pins,'implementation_sha256_after':pins.copy(),'all_source_pins_unchanged':True,
            'states':[state|{'status':'passed','validation':{'one_sided_simultaneous_loss_upper':.005,'F':4096,
                'independent_antithetic_pairs':2048}} for state in self.plan['state_order']],'output_artifacts':{}}
        self.save()
    def tearDown(self):self.temp.cleanup()
    def write(self,name,value):(self.root/name).write_text(json.dumps(value))
    def save(self):self.write('accuracy_result.json',self.result)
    def test_complete_fixed_fabricated_pass_admitted(self):accuracy_gate.validate_accuracy(self.root)
    def test_failed_or_unfinished_screen_rejected(self):
        for key in ['completed','all_numerical_checks_pass']:
            self.result[key]=False;self.save()
            with self.assertRaises(ValueError):accuracy_gate.validate_accuracy(self.root)
            self.result[key]=True
    def test_missing_state_rejected(self):
        self.result['states'].pop();self.save()
        with self.assertRaises(ValueError):accuracy_gate.validate_accuracy(self.root)
    def test_source_change_rejected(self):
        (self.root/'rollout.py').write_text('changed')
        with self.assertRaises(ValueError):accuracy_gate.validate_accuracy(self.root)
    def test_loss_above_threshold_rejected(self):
        self.result['states'][0]['validation']['one_sided_simultaneous_loss_upper']=.02;self.save()
        with self.assertRaises(ValueError):accuracy_gate.validate_accuracy(self.root)
    def test_wrong_antithetic_inference_unit_rejected(self):
        self.result['states'][0]['validation']['independent_antithetic_pairs']=4096;self.save()
        with self.assertRaises(ValueError):accuracy_gate.validate_accuracy(self.root)
    def test_changed_screen_plan_rejected(self):
        self.plan['production_fantasies']=128;self.write('NUMERICAL_SCREEN.json',self.plan)
        with self.assertRaises(ValueError):accuracy_gate.validate_accuracy(self.root)

if __name__=='__main__':unittest.main()
