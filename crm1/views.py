from django.shortcuts import render,redirect
from django.http import HttpResponse
from django.forms import inlineformset_factory
from django.contrib.auth.models import Group
from .models import *
from .forms import OrderForm,CreateUserForm,CustomerForm
from .filter import OrderFilter
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from .decorators import admin_only, allowed_users, unauthenticated_user


@unauthenticated_user
def registerPage(req):   
    form=CreateUserForm()
    if req.method == 'POST':
        form=CreateUserForm(req.POST)
        if form.is_valid():
            user=form.save()
            username=form.cleaned_data.get('username')
            messages.success(req,'Account was created -- ' + username)
            return redirect('login')

    context={'form':form}
    return render(req,'account/register.html',context)

@unauthenticated_user
def loginPage(req):
    if req.method=='POST':
        username=req.POST.get('username')
        password=req.POST.get('password')

        user =authenticate(req,username=username,password=password)
        
        if user is not None:
            login(req,user)
            return redirect('home')
        else:
            messages.info(req,'Username or Password incorrect')
            
    return render(req,'account/login.html')


def logoutUser(req):
    logout(req)
    return redirect('login')

def account(req):
    customer=req.user.customer
    form=CustomerForm(instance=customer)
    if req.method=='POST':
        form=CustomerForm(req.POST,req.FILES,instance=customer)
        if form.is_valid():
            form.save()
    context={'form':form} 
    return render(req,'account/account_setting.html',context)


@login_required(login_url='login')
@admin_only
def home(req):
    order=Order.objects.all()
    customer=Customer.objects.all()
    
    total_customer=customer.count()

    total_order=order.count()
    pending=order.filter(status="Pending").count()
    delivered=order.filter(status="Delivered").count()
    context={'order':order,'customer':customer,'total_order':total_order,'pending':pending,
                  'delivered':delivered}

    return render(req,'account/dashboard.html',context)

@login_required(login_url='login')
@allowed_users(allowed_roles=['customer'])
def userPage(req):
    orders=req.user.customer.order_set.all()
    
    total_order=orders.count()
    pending=orders.filter(status="Pending").count()
    delivered=orders.filter(status="Delivered").count()

    context={'orders':orders,'total_order':total_order,'pending':pending,
                  'delivered':delivered}
    return render(req,'account/user.html',context)


@login_required(login_url='login')
@allowed_users(allowed_roles=['admin'])
def products(req):
    products=Product.objects.all()
    return render(req,'account/products.html',{'products':products})


@login_required(login_url='login')
@allowed_users(allowed_roles=['admin'])
def customer(req,pk_test):
    customer=Customer.objects.get(id=pk_test)
    orders=customer.order_set.all()
    orders_count=orders.count()
    myfilter=OrderFilter(req.GET, queryset=orders)
    orders=myfilter.qs

    
    context={'customer':customer,'orders':orders,'orders_count':orders_count,'myfilter':myfilter}
    
    return render(req,'account/customer.html',context)


@login_required(login_url='login')
@allowed_users(allowed_roles=['admin'])
def createOrder(req,pk):
    OrderFormSet=inlineformset_factory(Customer,Order,fields=('product','status'),extra=5)
    customer=Customer.objects.get(id=pk)
    formset=OrderFormSet(queryset=Order.objects.none(),instance=customer)
    # form=OrderForm(initial={'customer':customer})
    if req.method =='POST':
        # form=OrderForm(req.POST)
        formset=OrderFormSet(req.POST,instance=customer)
        if formset.is_valid():
            formset.save()
            return redirect('/')
        
    context={'formset':formset}
    return render(req,'account/order_form.html',context)


@login_required(login_url='login')
@allowed_users(allowed_roles=['admin'])
def updateOrder(req,pk):
    order=Order.objects.get(id=pk)
    form=OrderForm(instance=order)
    if req.method =='POST':
        form=OrderForm(req.POST,instance=order)
        if form.is_valid():
            form.save()
            return redirect('/')
    context={'form':form}
    return render(req,'account/order_form.html',context)

@login_required(login_url='login')
def deleteOrder(req, pk):
    order = Order.objects.get(id=pk)
    if req.method=='POST':
        order.delete()
        return redirect('/')
    context={'item':order}
    return render(req, 'account/delete.html', context)
