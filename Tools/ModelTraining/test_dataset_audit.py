import unittest
from dataset_audit import canonical, group_splits, audit

class DatasetAuditTests(unittest.TestCase):
    def testNamesPathsAndOutputLocationsDoNotCreateHeldOutCases(self):
        pairs=[
          ('src/a.go:2:3: undefined: first', 'other/b.go:9:4: undefined: second'),
          ('PHP Fatal error: Call to undefined function send_invoice()', 'PHP Fatal error: Call to undefined function render_report()'),
          ('PHP Fatal error: save(): Argument #1 ($count) must be of type int, string given', 'PHP Fatal error: publish(): Argument #3 ($total) must be of type int, string given'),
          ('a.sh: line 2: FIRST: unbound variable', 'b.sh: line 9: SECOND: unbound variable'),
          ('no such table: invoices','no such table: accounts'),
        ]
        for first,second in pairs:
            self.assertEqual(canonical(first),canonical(second))
            rows={'train':[dict(text=first,label='example',group='a')],'validation':[], 'test':[dict(text=second,label='example',group='b')]}
            result=group_splits(rows)
            self.assertFalse(result['test'])
            self.assertEqual(len({r['group'] for r in result['train']}),1)
    def testTypesAndReservedSyntaxTokensRemainDifferent(self):
        self.assertNotEqual(canonical('expected int, got string'),canonical('expected string, got int'))
        self.assertNotEqual(canonical('Syntax error: "fi" unexpected'),canonical('Syntax error: "done" unexpected'))
    def testCommittedSplitsPassLeakageAndLabelAudit(self):
        audit()

if __name__=='__main__': unittest.main()
