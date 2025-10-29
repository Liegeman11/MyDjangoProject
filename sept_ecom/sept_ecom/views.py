from .forms import exampleForm
from django.http import HttpResponse
from django.shortcuts import render 

def contact_page(request):
    if request.method == 'POST':
        form = exampleForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            message = form.cleaned_data['message']
            return HttpResponse(f"Thank you {name}, we have received your message.")
    else:
        form = exampleForm()
    return render(request, "form_page.html", {'form':form})