from django.test import SimpleTestCase
from django.urls import reverse

class PaymentPageTests(SimpleTestCase):
    # SimpleTestCase disallows database queries by default.
    def test_entry_redirects_to_booking(self):
        self.assertRedirects(self.client.get('/'), reverse('payment:booking'))

    def test_both_pages_render_without_database(self):
        for name, template in [('booking', 'payment/payment.html'), ('checkout', 'payment/checkout.html')]:
            with self.subTest(page=name):
                response = self.client.get(reverse('payment:' + name))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template)
                self.assertContains(response, 'IU 2026 CONCERT THE WINNING')
                self.assertContains(response, '/static/payment/js/payment.js')

    def test_navigation_and_mock_configuration(self):
        self.assertContains(self.client.get(reverse('payment:booking')), reverse('payment:checkout'))
        response = self.client.get(reverse('payment:checkout'))
        self.assertContains(response, reverse('payment:booking'))
        self.assertEqual(response.context['mock_config']['prices']['VIP'], 154000)
        self.assertEqual(response.context['mock_config']['fee'], 2000)


class MockPaymentFlowTests(SimpleTestCase):
    def payload(self, **changes):
        response = self.client.get(reverse('payment:checkout'))
        data = {
            'date': '2026-11-16', 'grade': 'VIP', 'seats': '["7-12", "7-13"]',
            'discount': 'youth', 'method': '신용카드', 'card': '신한카드',
            'installment': '3개월', 'approval_code': 'DEMO',
            'terms_finance': 'on', 'terms_privacy': 'on', 'terms_provider': 'on',
            'attempt': response.context['payment_attempt'],
        }
        data.update(changes)
        return data

    def test_success_and_receipt_snapshot_without_database(self):
        data = self.payload(total='1', title='조작된 공연')
        response = self.client.post(reverse('payment:mock_pay'), data)
        self.assertRedirects(response, reverse('payment:complete'))
        page = self.client.get(reverse('payment:complete'))
        self.assertTemplateUsed(page, 'payment/payment_complete.html')
        receipt = page.context['receipt']
        self.assertEqual(receipt['total'], 250400)
        self.assertEqual(receipt['discount'], 61600)
        self.assertEqual(receipt['quantity'], 2)
        self.assertEqual(receipt['method'], '신용카드')
        self.assertEqual(receipt['card'], '신한카드')
        self.assertEqual(receipt['installment'], '3개월')
        self.assertIn('2026.11.16', receipt['schedule'])
        self.assertEqual(receipt['seats'], ['1층 D구역 7열 12번', '1층 D구역 7열 13번'])
        self.assertRegex(receipt['code'], r'^RSV-\d{8}-[A-F0-9]{12}$')
        self.assertNotContains(page, '조작된 공연')
        self.assertEqual(self.client.get(reverse('payment:complete')).context['receipt']['code'], receipt['code'])
        self.assertEqual(self.client.get(reverse('payment:booking')).status_code, 200)
        self.assertEqual(self.client.get(reverse('payment:checkout')).status_code, 200)

    def test_complete_requires_success(self):
        self.assertRedirects(self.client.get(reverse('payment:complete')), reverse('payment:checkout'))

    def test_invalid_inputs_never_create_receipt(self):
        invalid = [
            {'method': ''}, {'method': 'unknown'}, {'terms_finance': ''},
            {'terms_privacy': ''}, {'terms_provider': ''}, {'approval_code': ''},
            {'approval_code': 'wrong'}, {'card': ''}, {'installment': ''},
            {'seats': '[]'}, {'seats': '["7-12", "7-12"]'},
            {'seats': '["7-9"]'}, {'seats': '["99-1"]'}, {'seats': 'null'},
            {'seats': '["2-1","2-2","2-3","2-4","2-5"]'},
            {'date': 'missing'}, {'grade': 'fake'}, {'discount': 'fake'},
        ]
        for change in invalid:
            with self.subTest(change=change):
                response = self.client.post(reverse('payment:mock_pay'), self.payload(**change))
                self.assertRedirects(response, reverse('payment:checkout'))
                self.assertNotIn('payment_receipt', self.client.session)

    def test_payment_endpoint_requires_post_and_valid_attempt(self):
        self.assertEqual(self.client.get(reverse('payment:mock_pay')).status_code, 405)
        data = self.payload(attempt='invalid')
        self.assertRedirects(self.client.post(reverse('payment:mock_pay'), data), reverse('payment:checkout'))

    def test_sequential_retry_reuses_receipt_and_rejects_changed_request(self):
        data = self.payload()
        self.client.post(reverse('payment:mock_pay'), data)
        code = self.client.session['payment_receipt']['code']
        self.assertRedirects(self.client.post(reverse('payment:mock_pay'), data), reverse('payment:complete'))
        self.assertEqual(self.client.session['payment_receipt']['code'], code)
        data['discount'] = 'none'
        self.assertRedirects(self.client.post(reverse('payment:mock_pay'), data), reverse('payment:checkout'))

    def test_other_methods_and_coupon(self):
        data = self.payload(method='계좌이체', card='', installment='', discount='coupon')
        self.assertRedirects(self.client.post(reverse('payment:mock_pay'), data), reverse('payment:complete'))
        receipt = self.client.session['payment_receipt']
        self.assertEqual(receipt['total'], 302000)
        self.assertEqual(receipt['card'], '')

    def test_csrf_is_enforced(self):
        from django.test import Client
        self.client = Client(enforce_csrf_checks=True)
        data = self.payload()
        self.assertEqual(self.client.post(reverse('payment:mock_pay'), data).status_code, 403)
        data['csrfmiddlewaretoken'] = self.client.cookies['csrftoken'].value
        self.assertRedirects(self.client.post(reverse('payment:mock_pay'), data), reverse('payment:complete'))
