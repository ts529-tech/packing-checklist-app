"""
URL configuration for packingweb project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.urls import path, include
from django.http import HttpResponseRedirect
import os

def home_redirect(request):
    return HttpResponseRedirect('/packing_checklist/generate/')

urlpatterns = [
    path('packing_checklist/', include('packing_checklist.urls')),
    path('', home_redirect, name='home'),
]

# Only include admin in development (not production App Engine)
if os.environ.get('ENV') != 'production':
    from django.contrib import admin
    urlpatterns.insert(0, path('admin/', admin.site.urls))
