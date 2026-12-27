from django.shortcuts import render, HttpResponse
from django.shortcuts import render, render_to_response
from django.template import RequestContext
from django.contrib.auth import authenticate, login
from django.contrib.auth import logout
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from .forms import UserForm, CommentForm
from .models import Post, Comment
from django import template
from django.template.loader import get_template 
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator

from .forms import NewsUserForm, ContactForm
from . models import NewsUsers, Contact

# Create your views here.
def about(request):
    if request.user.is_authenticated:
        return render(request, 'bcmp/aboutU.html', {})
    else:
        return render(request, 'bcmp/about.html', {})

def newsletter_subscribe(request):
  if request.method == 'POST':
    form = NewsUserForm(request.POST)
    if form.is_valid():
      instance = form.save()
      print('Votre email est envoyer avec succes')
  else:
    form = NewsUserForm()
  context = {'emailform':form}
  template = "bcmp/newslettersuccess.html"
  return render(request, template, context)

def contact(request):
    if request.user.is_authenticated:
      if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
          instance = form.save()
          print('Votre message est envoyer avec succes')
      else:
        form = ContactForm()
      context = {'contactform':form}
      template = "bcmp/contactU.html"
      return render(request, template, context)

    else:
      if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
          instance = form.save()
          print('Votre message est envoyer avec succes')
      else:
        form = ContactForm()
      context = {'contactform':form}
      template = "bcmp/contact.html"
      return render(request, template, context)



def logout_user(request):
    logout(request)
    return redirect('/Acceuil/')

def login_user(request):
    if request.user.is_authenticated:
        return render(request, 'bcmp/login_error.html', {})
    else:
        if request.method == "POST":
            username = request.POST['username']
            password = request.POST['password']
            user = authenticate(username=username, password=password)
            if user is not None:
                if user.is_active:
                    login(request, user)
                    return redirect('/Acceuil/')
                else:
                    return render(request, 'bcmp/login.html', {'error_message': "Votre compte n'est pas disponible"})
            else:
                return render(request, 'bcmp/login.html', {'error_message': "Nom d'utilisateur ou mot de passe invalide"})
        return render(request, 'bcmp/login.html', {})
        


def register(request):
    form = UserForm(request.POST or None)
    if form.is_valid():
        user = form.save(commit=False)
        username = form.cleaned_data['username']
        email = form.cleaned_data['email']
        password = form.cleaned_data['password']
        user.set_password(password)
        user.save()
        user = authenticate(username=username, email=email, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                return redirect('/Acceuil/')
    context = {
        "form": form,
    }
    return render(request, 'bcmp/register.html', context)


def pageA(request):
    posts = Paginator(Post.objects.all(), 5).get_page(request.GET.get('page'))
    template = 'bcmp/acceuilU.html' if request.user.is_authenticated else 'bcmp/acceuil.html'
    return render(request, template, {'posts': posts})


# @login_required(login_url='/Connecter/')
def post_detail(request, year, month, day, post):
    post = get_object_or_404(Post, slug=post)
    comments = post.comments.filter(active=True)
    if request.method == 'POST':
        comment_form = CommentForm(data=request.POST)
        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.post = post
            new_comment.save()
    else:
        comment_form = CommentForm()

    posts = Paginator(Post.objects.all(), 4).get_page(request.GET.get('page'))
    return render(request,'bcmp/post_detail.html',
        {'posts': posts,
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
        })  
    

def handler404(request, exception, template_name="404.html"):
    response = render_to_response("404.html")
    response.status_code = 404
    return response

def handler403(request, exception, template_name="403.html"):
    response = render_to_response("403.html")
    response.status_code = 403
    return response

def handler500(request, exception, template_name="500.html"):
    response = render_to_response("500.html")
    response.status_code = 500
    return response
