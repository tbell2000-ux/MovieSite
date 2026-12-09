
from django.shortcuts import render, redirect
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, get_user_model
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import CreateView

from .forms import SignUpForm
from .models import Movie, Genre

User = get_user_model()


def home(request):
    database_movies = Movie.objects.prefetch_related('genres').all()

    movie_data = []

    for movie in database_movies:
        hours = movie.runtime_hour or 0
        minutes = movie.runtime_minutes or 0

        if hours and minutes:
            runtime = f"{hours}h {minutes}m"
        elif hours:
            runtime = f"{hours}h"
        elif minutes:
            runtime = f"{minutes}m"
        else:
            runtime = ""

        movie_data.append({
            "id": movie.id,
            "title": movie.title,
            "year": movie.year,
            "runtime": runtime,
            "genres": list(movie.genres.values_list("name", flat=True)),
            "overview": movie.overview,
            "featured": movie.is_featured,
            "poster": movie.poster_url.url if movie.poster_url else "",
            "trailer": movie.trailer_url,
        })

    return render(request, "home.html", {
        "movie_data": movie_data,
    })


def get_next_url(request):
    next_url = request.POST.get("next") or request.GET.get("next") or ""

    is_safe = url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    )

    return next_url if is_safe else settings.LOGIN_REDIRECT_URL


def signup(request):
    if request.user.is_authenticated:
        return redirect(get_next_url(request))

    if request.method == "POST":
        form = SignUpForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                f"Welcome, {user.username}! You're logged in."
            )

            return redirect(get_next_url(request))
    else:
        form = SignUpForm()

    context = {
        "form": form,
        "next": request.POST.get("next") or request.GET.get("next", ""),
    }

    return render(request, "registration/signup.html", context)


class UsersingupView(CreateView):
    form_class = SignUpForm
    template_name = 'registration/signup.html'
    success_url = reverse_lazy('login')
