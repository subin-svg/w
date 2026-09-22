import hashlib
import json
from uuid import uuid4
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.cache import never_cache
from .forms import MockPaymentForm
from .services import create_mock_receipt
from .mock_data import PERFORMANCE, DATES, PRICING, CARDS, RECOMMENDATIONS

def context():
    return {'performance': PERFORMANCE, 'dates': DATES, 'prices': PRICING, 'cards': CARDS, 'mock_config': {'prices': PRICING, 'fee': 2000, 'maxSeats': 4, 'dates': {d['id']: f"{d['id'][:4]}.{d['label']} {d['time']}" for d in DATES}}}

def booking(request):
    return render(request, 'payment/payment.html', context())

@never_cache
def checkout(request):
    data = context()
    # Reuse the pending attempt for retry/double-click handling. A new checkout
    # after completion starts a new demo attempt.
    if not request.session.get('payment_attempt') or request.session.get('payment_receipt'):
        request.session['payment_attempt'] = uuid4().hex
    data['payment_error'] = request.session.pop('payment_error', '')
    data['payment_attempt'] = request.session['payment_attempt']
    return render(request, 'payment/checkout.html', data)

@require_POST
@never_cache
def process_mock_payment(request):
    form = MockPaymentForm(request.POST)
    if not form.is_valid():
        request.session['payment_error'] = ' '.join(str(error) for errors in form.errors.values() for error in errors)
        return redirect('payment:checkout')
    data = form.cleaned_data
    if data['attempt'] != request.session.get('payment_attempt'):
        request.session['payment_error'] = '결제 화면을 새로 열고 다시 시도해주세요.'
        return redirect('payment:checkout')
    fingerprint = hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    previous = request.session.get('payment_receipt')
    if previous and previous.get('attempt') == data['attempt']:
        if previous.get('fingerprint') != fingerprint:
            request.session['payment_error'] = '처리된 결제 요청입니다. 결제 화면을 다시 열어주세요.'
            return redirect('payment:checkout')
    else:
        receipt = create_mock_receipt(data)
        receipt.update(attempt=data['attempt'], fingerprint=fingerprint)
        request.session['payment_receipt'] = receipt
    return redirect('payment:complete')

@require_GET
@never_cache
def payment_complete(request):
    receipt = request.session.get('payment_receipt')
    if not receipt:
        return redirect('payment:checkout')
    data = context()
    data['receipt'] = receipt
    data['recommendations'] = RECOMMENDATIONS
    return render(request, 'payment/payment_complete.html', data)
