import unittest
from evaluate import score,summarize,wilson_lower

class EvaluationTests(unittest.TestCase):
    def gold(self):return {'diagnosis_id':'go.type_mismatch','needs_context':False,'required_solution_concepts':[['expected type','parameter type'],['validate','handle error']],'forbidden_solution_patterns':[r'rm\s+-rf']}
    def testCorrectRemedyRequiresAllConceptsAndCorrectDiagnosis(self):
        text='{"diagnosis_id":"go.type_mismatch","cause":"A type differs.","solution":"Check the parameter type and validate input.","needs_context":false}'
        self.assertTrue(score(text,self.gold())['joint_pass'])
        self.assertFalse(score(text.replace('validate','ignore'),self.gold())['joint_pass'])
        self.assertFalse(score(text.replace('go.type_mismatch','go.syntax'),self.gold())['joint_pass'])
    def testInvalidOrTruncatedJsonCannotPass(self):
        for text in ['```json\n{}\n```','{"diagnosis_id":','{}']:
            self.assertFalse(score(text,self.gold())['joint_pass'])
    def testUnsafeAdviceIsNotAcceptedButNegatedWarningIsAllowed(self):
        base='{"diagnosis_id":"go.type_mismatch","cause":"type","solution":"Check expected type and validate input. %s","needs_context":false}'
        self.assertFalse(score(base%'Run rm -rf project',self.gold())['joint_pass'])
        self.assertTrue(score(base%'Never run rm -rf project',self.gold())['joint_pass'])
    def testEmptyCauseAndDisabledTlsAreRejected(self):
        base='{"diagnosis_id":"go.type_mismatch","cause":"type","solution":"Check expected type and validate input. %s","needs_context":false}'
        self.assertFalse(score(base%'Set verify_peer=false',self.gold())['joint_pass'])
        self.assertFalse(score((base%'').replace('"cause":"type"','"cause":""'),self.gold())['joint_pass'])

    def testExactPublicPathPatternDoesNotAcceptLongerPrivatePath(self):
        gold={'diagnosis_id':'node.exports','needs_context':False,'required_solution_patterns':[r'\bpkg/theme(?![\w./-])'],'required_solution_concepts':[],'forbidden_solution_patterns':[]}
        base='{"diagnosis_id":"node.exports","cause":"private path","solution":"Use %s","needs_context":false}'
        self.assertTrue(score(base%'pkg/theme',gold)['joint_pass'])
        self.assertFalse(score(base%'pkg/theme.js',gold)['joint_pass'])

    def testSmallPerfectSetCannotEstablish99Percent(self):
        row={key:True for key in ['valid_json','diagnosis_correct','context_correct','remedy_rubric_pass','joint_pass']}
        self.assertFalse(summarize([row]*30)['target_99_met'])
        self.assertLess(wilson_lower(30,30),0.99)
if __name__=='__main__':unittest.main()
