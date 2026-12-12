from django.shortcuts import render, redirect, get_object_or_404,HttpResponse
from django.utils import timezone
from django.contrib import messages
from .models import Medicine, Payment
from .forms import MedicineForm


def home(request):
    medicines = Medicine.objects.all()
    return render(request, 'store/home.html', {'medicines': medicines})


def add_medicine(request):
    if request.method == 'POST':
        name = request.POST['name']
        company = request.POST['company']
        price = request.POST['price']
        quantity = request.POST['quantity']
        image = request.FILES.get('image')

        Medicine.objects.create(
            name=name,
            company=company,
            price=price,
            quantity=quantity,
            image=image
        )
        return redirect('home')
    return render(request, 'store/add_medicine.html')


def update_medicine(request, id):
    medicine = get_object_or_404(Medicine, id=id)
    if request.method == 'POST':
        form = MedicineForm(request.POST, request.FILES, instance=medicine)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = MedicineForm(instance=medicine)
    return render(request, 'store/update_medicine.html', {'form': form})


def delete_medicine(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    medicine.delete()
    return redirect('home')


def add_to_cart(request, med_id):
    cart = request.session.get('cart', [])

    med_id = int(med_id)

    for item in cart:
        if item['id'] == med_id:
            item['quantity'] += 1
            break
    else:
        cart.append({'id': med_id, 'quantity': 1})  

    request.session['cart'] = cart
    return redirect('cart')

def view_cart(request):
    cart = request.session.get('cart', [])
    cart_items = []

    total = 0
    for entry in cart:
        med = get_object_or_404(Medicine, id=entry['id'])
        quantity = entry['quantity']
        subtotal = med.price * quantity
        total += subtotal
        cart_items.append({
            'id': med.id,
            'name': med.name,
            'company': med.company,
            'price': med.price,
            'quantity_selected': quantity,
            'subtotal': subtotal,
            'image': med.image,
        })

    return render(request, 'store/cart.html', {'cart_items': cart_items, 'total': total})


def remove_from_cart(request, med_id):
    cart = request.session.get('cart', [])
    cart = [item for item in cart if item['id'] != med_id]
    request.session['cart'] = cart
    return redirect('cart')


def buy_now(request, medicine_id):
    request.session['single_buy'] = medicine_id
    return redirect('payment_form')

import time

def dummy_payment(request):
    data = request.session.get('pending_payment')
    if not data:
        return redirect('home')

    if request.method == 'POST':

        Payment.objects.create(
            items=f"{data['name']} (x{data['quantity']})",
            total_amount=data['total'],
            method=data['method'],
            status='Paid'
        )
        request.session.pop('pending_payment')
        return redirect('payment_success')

    return render(request, 'store/dummy_payment.html', {'payment': data})


def checkout(request, medicine_id):
    medicine = get_object_or_404(Medicine, id=medicine_id)
    return render(request, 'store/checkout.html', {'medicine': medicine})


def payment(request):
    return render(request, 'store/payment.html')


from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.utils import timezone
import json
@login_required
def payment_form(request):
    cart = request.session.get('cart', [])
    if not cart:
        return redirect('cart')

    items = []
    for item in cart:
        med = Medicine.objects.get(id=item['id'])
        items.append({
            "id": med.id,
            "name": med.name,
            "price": float(med.price),
            "quantity": item['quantity']
        })

    total = sum(item["price"] * item["quantity"] for item in items)

    if request.method == 'POST':
        method = request.POST.get('method', 'QR')
        request.session['temp_items'] = items
        request.session['temp_total'] = total
        request.session['temp_method'] = method
        return redirect('dummy_payment')

    return render(request, 'store/payment_form.html', {'total': total})


import json

def payment_history(request):
    payments = Payment.objects.filter(user=request.user).order_by('-payment_date')

    for payment in payments:
        try:
            payment.items = json.loads(payment.items)  # <- yeh line important hai
        except json.JSONDecodeError:
            payment.items = []

    return render(request, 'store/payment_history.html', {'payments': payments})


def confirm_payment(request):
    cart = request.session.get('cart', [])
    cart_items = Medicine.objects.filter(id__in=cart)
    total = sum(item.price for item in cart_items)
    item_names = ', '.join(item.name for item in cart_items)

    if cart_items:  
        Payment.objects.create(
            items=item_names,
            total_amount=total,
            method="QR",  
            status="Paid"
        )
        request.session['cart'] = []  
        messages.success(request, "Payment successful and added to history.")
    return redirect('payment_success')

def increase_quantity(request, med_id):
    cart = request.session.get('cart', [])
    for item in cart:
        if item['id'] == med_id:
            item['quantity'] += 1
            break
    request.session['cart'] = cart
    return redirect('cart')

def decrease_quantity(request, med_id):
    cart = request.session.get('cart', [])
    for item in cart:
        if item['id'] == med_id:
            if item['quantity'] > 1:
                item['quantity'] -= 1
            else:
                cart = [i for i in cart if i['id'] != med_id]  # remove item if qty is 1
            break
    request.session['cart'] = cart
    return redirect('cart')

def payment(request):
    return render(request, 'store/payment.html')

def home(request):
    query = request.GET.get('q')
    if query:
        medicines = Medicine.objects.filter(name__icontains=query)
    else:
        medicines = Medicine.objects.all()
    return render(request, 'store/home.html', {'medicines': medicines})
from django.db.models import Q
def home(request):
    q = request.GET.get('q', '')
    medicines = Medicine.objects.filter(
        Q(name__icontains=q) | Q(company__icontains=q)
    ) if q else Medicine.objects.all()
    return render(request, 'store/home.html', {'medicines': medicines})

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import render, redirect

def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'store/login.html', {'form': form})

def user_logout(request):
    logout(request)
    return redirect('login')

from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import render, redirect

def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, "Registration successful. You can now login.")
        return redirect('login')

    return render(request, 'store/register.html')


from django.shortcuts import render, get_object_or_404
from .models import Payment
import json
from django.utils.timezone import localtime



import json

def download_invoice(request, payment_id):
    from django.shortcuts import get_object_or_404
    import json

    payment = get_object_or_404(Payment, id=payment_id)

    try:
        items = json.loads(payment.items)
    except json.JSONDecodeError:
        items = []

    context = {
        'payment': payment,
        'items': items
    }
    return render(request, 'store/invoice_template.html', context)

from .utils import render_to_pdf  # import utility

def download_invoice(request, payment_id):
    import json
    from django.shortcuts import get_object_or_404

    payment = get_object_or_404(Payment, id=payment_id)

    try:
        items = json.loads(payment.items)
    except json.JSONDecodeError:
        items = []

    context = {
        'payment': payment,
        'items': items,
        'user': request.user
    }

    pdf = render_to_pdf('store/invoice_template.html', context)
    filename = f"Invoice_{payment.id}.pdf"
    
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

@csrf_exempt
def chatbot_response(request):
    if request.method == "POST":
        data = json.loads(request.body)
        user_message = data.get("message", "").lower()
        if "cold" in user_message or "fever" in user_message:
           reply = "😷 For cold/fever, you can take Dolo 650 or Coldact. Rest well! Anything else?"
        elif "headache" in user_message:
           reply = "🤕 For headache, Saridon or Crocin Pain Relief is helpful. Let me know if it's frequent."
        elif "add" in user_message or "cart" in user_message:
           reply = "🛒 You can add medicines to cart by logging in and clicking 'Add to Cart'. Need help with that?"
        elif "help" in user_message:
           reply = "💡 I'm MedBot! Ask me about symptoms, medicine, or cart help."
        elif "hi" in user_message or "hello" in user_message:
           reply = "👋 Hello! I'm MedBot, your assistant. How can I help you today?"

        else:
           reply = "🤖 I'm MedBot! I can assist with medicines, symptoms, or shopping help."


        return JsonResponse({"reply": reply})

from django.shortcuts import render, get_object_or_404

def payment_success(request, payment_id):
    payment = Payment.objects.get(id=payment_id)
    return render(request, 'store/payment_success.html', {'payment': payment})

@login_required
def payment_confirm(request):
    if request.method == 'POST':
        items = request.session.get('payment_items', [])
        total = request.session.get('payment_total', 0)

        payment = Payment.objects.create(
            items=json.dumps(items),
            total_amount=total,
            method='QR',
            status='Paid',
            user=request.user,
            payment_date=timezone.now()
        )

        request.session['cart'] = []
        return redirect('payment_success', payment_id=payment.id)
    return redirect('payment_form')
# Confirm dummy payment and save
from django.contrib.auth.decorators import login_required
@login_required
def dummy_payment_confirm(request):
    items = request.session.get('temp_items')
    total = request.session.get('temp_total')
    method = request.session.get('temp_method', 'QR')

    if not items or not total:
        return redirect('cart')

    payment = Payment.objects.create(
        user=request.user,
        items=json.dumps(items),
        total_amount=total,
        method=method,
        status='Paid'
    )

    # Clear session
    request.session.pop('temp_items', None)
    request.session.pop('temp_total', None)
    request.session.pop('temp_method', None)
    request.session['cart'] = []

    return redirect('payment_success', payment_id=payment.id)

@login_required
def dummy_payment(request):
    items = request.session.get('temp_items')
    total = request.session.get('temp_total')
    method = request.session.get('temp_method')

    if not items or not total or not method:
        return redirect('payment_form')

    if request.method == 'POST':
        payment = Payment.objects.create(
            user=request.user,
            items=json.dumps(items),
            total_amount=total,
            method=method,
            status='Paid'
        )

        request.session.pop('temp_items', None)
        request.session.pop('temp_total', None)
        request.session.pop('temp_method', None)
        request.session['cart'] = []

        return redirect('payment_success', payment_id=payment.id)

    return render(request, 'store/dummy_payment.html', {
        'payment': {
            'total': total,
            'method': method
        }
    })
