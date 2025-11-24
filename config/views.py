from django.shortcuts import render, redirect

# Create your views here.

def home(request):
    return redirect('/list-employed/')

def view(request):

    return render(request, "base/body.html")
