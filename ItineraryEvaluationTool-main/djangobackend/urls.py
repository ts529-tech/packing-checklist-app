"""
URL configuration for djangobackend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from .views.all_algo_view import AllAlgoView
from .views.prolific_id_input_view import ProlificIdInputView
from .views.single_algo_view import SingleAlgoView
from .views.user_choice_view import UserChoiceInputView
from .views.single_algo_rating_view import SingleAlgoRatingView
from .views.algo_comparison_view import AlgoComparisonView
from .views.exit_code_view import ExitCodeView

urlpatterns = [
    # path("admin/", admin.site.urls),
    path("single_algo/", SingleAlgoView.as_view(), name="single_algo"),
    path("all_algos/", AllAlgoView.as_view(), name="all_algorithms"),
    path("prolific_id/", ProlificIdInputView.as_view(), name="prolific_id"),
    path("user_choice/", UserChoiceInputView.as_view(), name="user_choice"),
    path(
        "single_algo_rating/", SingleAlgoRatingView.as_view(), name="single_algo_rating"
    ),
    path(
        "algo_comparison/", AlgoComparisonView.as_view(), name="algo_comparison"
    ),
    path("exit_code/", ExitCodeView.as_view(), name="exit_code"),
]

# Add static file serving
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
