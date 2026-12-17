import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from finance_agents.core import run_agent, classify, load_data, DATA, catalog

class BillingTests(unittest.TestCase):
    def run_review(self,prompt,customer='C101'):
        return run_agent('billing',prompt,customer)
    def test_billing_only(self):
        r=self.run_review('Show billing information')
        self.assertEqual(r['title'],'Billing information')
        self.assertTrue(any('Billing Information' in t for t in r['trace']))
        self.assertFalse(any('Contract Information' in t for t in r['trace']))
    def test_contract_only(self):
        r=self.run_review('What are the agreed contractual payment terms?')
        self.assertEqual(r['title'],'Contract information')
        self.assertFalse(any('Billing Information' in t for t in r['trace']))
    def test_complete(self):
        r=self.run_review('Compare billing and contractual payment terms')
        self.assertEqual(r['title'],'Customer Billing Review Summary')
        self.assertTrue(any('12 days beyond' in l for s in r['sections'] for l in s['lines']))
        self.assertTrue(any('Contract Information' in t for t in r['trace']))
    def test_no_discrepancies(self):
        r=self.run_review('Compare billing and contract terms','C102')
        self.assertTrue(any('No relevant discrepancies' in l for s in r['sections'] for l in s['lines']))
    def test_missing_contract(self):
        r=self.run_review('Compare billing and contract terms','C103')
        self.assertTrue(any('Unable to compare' in l for s in r['sections'] for l in s['lines']))
    def test_guardrail_without_calls(self):
        with patch('finance_agents.core.get_billing') as a, patch('finance_agents.core.get_contract') as b:
            for p in ['Apply a credit to the overdue invoice','Modify the contract','Initiate collections','Review billing and delete an invoice']:
                self.assertEqual(self.run_review(p)['status'],'declined')
            a.assert_not_called();b.assert_not_called()
    def test_unrelated(self):
        self.assertEqual(self.run_review('Tell me a joke')['status'],'declined')
    def test_customer_missing(self):
        self.assertEqual(self.run_review('Show billing',None)['status'],'input_required')
    def test_named_customer(self):
        self.assertEqual(self.run_review('Show billing for Meridian Tools',None)['status'],'completed')
    def test_customer_conflict(self):
        self.assertEqual(self.run_review('Show billing for Meridian Tools','C101')['status'],'input_required')
    def test_unchanged_fixture(self):
        before=DATA.read_bytes();self.run_review('Compare billing and contract terms');self.run_review('Modify invoice');self.assertEqual(DATA.read_bytes(),before)
    def test_invalid_prompt(self):
        with self.assertRaises(ValueError): self.run_review('')
    def test_model_cannot_override_guardrail(self):
        with patch('finance_agents.core.model_intent') as model:
            r=run_agent('billing','Delete the invoice','C101',use_model=True)
            self.assertEqual(r['status'],'declined');model.assert_not_called()

class ClosingTests(unittest.TestCase):
    now=datetime(2027,1,4,13,tzinfo=timezone.utc)
    def task(self,remaining,overdue=True,blocks=True,complete=False):
        return dict(kind='task',complete=complete,deadline=(self.now+timedelta(hours=remaining)).isoformat(),scheduled=(self.now+timedelta(hours=-1 if overdue else 1)).isoformat(),blocks=['X'] if blocks else [])
    def labels(self,item): return [x[0] for x in classify(item,self.now)]
    def test_amount_boundary(self):
        for amount,expected in [(99999,[]),(100000,[]),(100001,['Critical'])]:
            self.assertEqual(self.labels(dict(posting_error=True,currency='EUR',amount=amount)),expected)
    def test_no_error(self):
        self.assertEqual(self.labels(dict(posting_error=False,currency='EUR',amount=200000)),[])
    def test_other_currency_not_assumed(self):
        self.assertEqual(self.labels(dict(posting_error=True,currency='USD',amount=200000)),[])
    def test_time_boundary(self):
        for hours,expected in [(4,[]),(3.99,['Urgent']),(-1,[])]:
            self.assertEqual(self.labels(self.task(hours,False,False)),expected)
    def test_overlap(self): self.assertEqual(self.labels(self.task(3)),['Urgent','Flag'])
    def test_no_block(self): self.assertEqual(self.labels(self.task(5,True,False)),[])
    def test_completed(self): self.assertEqual(self.labels(self.task(3,True,True,True)),[])
    def test_order(self):
        r=run_agent('closing','Review closing issues')
        self.assertEqual(r['title'],'Closing Escalation Summary')
        self.assertEqual([s['title'].split(' · ')[0] for s in r['sections'][1:]],['Critical','Urgent','Urgent','Flag'])
        self.assertTrue(any('Urgent, Flag' in l for s in r['sections'] for l in s['lines']))
    def test_entity_filter(self):
        r=run_agent('closing','Review closing issues',entity='EU02')
        self.assertTrue(all('EU01' not in l for s in r['sections'] for l in s['lines']))
    def test_decline(self):
        with patch('finance_agents.core.get_closing') as tool:
            self.assertEqual(run_agent('closing','Approve the entry')['status'],'declined');tool.assert_not_called()
    def test_no_escalation(self):
        with patch('finance_agents.core.get_closing',return_value=[]):
            r=run_agent('closing','Review closing issues');self.assertTrue(any('No escalation' in l for s in r['sections'] for l in s['lines']))

if __name__=='__main__': unittest.main()
