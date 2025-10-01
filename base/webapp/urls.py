from django.urls import path,include
from .views import blog ,about, contact, home , register,blog_detail,user_login,user_logout,profile,blog_create,edit_blog,delete_blog, forgot_password_request, verify_otp, reset_password
from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [

path('',home,name='home'),
path('contact/',contact,name='contact'),
path('about/',about,name='about'),
path('blog/',blog,name='blog'),
path('login/',user_login,name='login'),
path('register/',register,name='register'),
path('logout/',user_logout,name='logout'),
path('blog/<slug:slug>/', blog_detail, name='blog_detail'),
path("ckeditor/", include("ckeditor_uploader.urls")),
path('profile/',profile,name='profile'),
path('create/', blog_create, name='blog_create'),
path('blog/edit/<slug:slug>/', edit_blog, name='edit_blog'),
path('blog/confirm_delete/<slug:slug>/', delete_blog, name='confirm_delete'),
path('forgot-password/',forgot_password_request, name='forgot_password_request'),
path('verify-otp/', verify_otp, name='verify_otp'),
path('reset-password/',reset_password, name='reset_password'),




]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
