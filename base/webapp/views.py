from django.shortcuts import render , redirect , get_object_or_404
# from django.http import HttpResponse
from django.core.paginator import Paginator
from .models import Contact ,Blog ,Category ,Comment, Profile ,ReplyComment, PasswordReset
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from .forms import CommentForm, ReplyCommentForm , SearchForm,BlogForm
from django.contrib.auth.decorators import login_required

from .utils import send_contact_mail
from django.db.models import Q
from django.views.decorators.cache import never_cache

"""
    ModelName.objects.get()
    ModelName.objects.first()
    ModelName.objects.last()
    ModelName.objects.all()
    ModelName.objects.filter())
    
"""
# ---------------------- Home View ----------------------
def home(request):
    try:
        query = request.GET.get('q', '')
        blogs = Blog.objects.all()

        if query:
            blogs = blogs.filter(Q(title__icontains=query) | Q(content__icontains=query))

        paginator = Paginator(blogs, 9)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {'page_obj': page_obj, 'search_query': query}
        return render(request, 'home.html', context)

    except Exception as e:
        messages.error(request, "Something went wrong loading the home page.")
        return render(request, 'home.html', {})    
    

def contact(request):
    if request.method == 'POST':
        try:
        #  Data Gather
            username = request.POST.get('name')
            email    = request.POST.get('email')
            mobile   = request.POST.get('mobile')
            message  = request.POST.get('msg')
            address  = request.POST.get('address')

            #  Save to DB
            contact_obj = Contact.objects.create(
                name=username,
                mobile=mobile,
                email=email,
                message=message,
                address=address
            )
            print('Contact Form Saved Successfully..............')

            #  Send email to admin
            send_contact_mail(username, message, email, mobile)

            #  Success message and redirect
            messages.success(request, "Your message has been sent successfully!")
            return redirect('home')
        except Exception as e:
            messages.error(request, "Failed to send your message. Please try again later.")
            return redirect('contact')

    else:
        return render(request, 'contact.html')


def about(request):
    try:
        return render(request, 'about.html')
    except Exception as e:
        messages.error(request, "Something went wrong loading the about page.")
        return render(request, 'about.html')


# ---------------------- Blog List View ----------------------
def blog(request):
    try:
        categories = Category.objects.all()
        blogs_by_category = []

        for category in categories:
            blogs = Blog.objects.filter(category_new=category).order_by('-created_at')
            if blogs.exists():
                blogs_by_category.append({'category': category, 'blogs': blogs})

        context = {'blogs_by_category': blogs_by_category}
        return render(request, 'blog.html', context)

    except Exception as e:
        messages.error(request, "Failed to load blogs.")
        return render(request, 'blog.html', {})

# ---------------------- Blog Detail View ----------------------
def blog_detail(request, slug):
    try:
        blog = get_object_or_404(Blog, slug=slug)
        blog.views += 1
        blog.save(update_fields=['views'])

        popular_blogs = Blog.objects.order_by('-views')[:2]
        categories = Category.objects.all()
        comments = Comment.objects.filter(blog=blog).order_by('-created_at')

        comment_form = CommentForm()
        reply_form = ReplyCommentForm()

        if request.method == 'POST':
            if not request.user.is_authenticated:
                messages.error(request, "Please login to comment or reply.")
                return redirect('login')

            # Reply form handling
            if 'comment_id' in request.POST:
                reply_form = ReplyCommentForm(request.POST)
                if reply_form.is_valid():
                    parent_comment = get_object_or_404(Comment, id=request.POST.get('comment_id'))
                    reply = reply_form.save(commit=False)
                    reply.user = request.user
                    reply.comment = parent_comment
                    reply.save()
                    messages.success(request, "Reply posted!")
                    return redirect('blog_detail', slug=slug)
                else:
                    messages.error(request, "Invalid reply form submission.")

            # Comment form handling
            else:
                comment_form = CommentForm(request.POST)
                if comment_form.is_valid():
                    comment = comment_form.save(commit=False)
                    comment.user = request.user
                    comment.blog = blog
                    comment.save()
                    messages.success(request, "Comment posted!")
                    return redirect('blog_detail', slug=slug)
                else:
                    messages.error(request, "Invalid comment form submission.")

        context = {
            'blog': blog,
            'categories': categories,
            'comments': comments,
            'comment_form': comment_form,
            'reply_form': reply_form,
            'popular_blogs': popular_blogs,
        }
        return render(request, "blog_detail.html", context)

    except Exception as e:
        messages.error(request, "Error loading blog details.")
        return redirect('blog')

# ---------------------- Register View ----------------------
def register(request):
    if request.method == "POST":
        try:
            username = request.POST.get("username", "").strip()
            email = request.POST.get("email", "").strip()
            password = request.POST.get("password", "")
            confirm_password = request.POST.get("confirm_password", "")

            if not username or not email or not password or not confirm_password:
                messages.error(request, "Please fill all the required fields.")
                return redirect("register")

            if password != confirm_password:
                messages.error(request, "Passwords do not match.")
                return redirect("register")

            if User.objects.filter(username=username).exists():
                messages.error(request, "This username is already taken.")
                return redirect("register")

            if User.objects.filter(email=email).exists():
                messages.error(request, "This email is already registered.")
                return redirect("register")

            from django.core.validators import validate_email
            from django.core.exceptions import ValidationError
            try:
                validate_email(email)
            except ValidationError:
                messages.error(request, "Enter a valid email address.")
                return redirect("register")

            user = User.objects.create_user(username=username, email=email, password=password)
            auth_login(request, user)
            messages.success(request, f"Welcome {username}, your account has been created!")
            return redirect("home")

        except Exception as e:
            messages.error(request, "Registration failed. Please try again.")
            return redirect("register")

    return render(request, "register.html")

# ---------------------- Login View ----------------------
def user_login(request):
    if request.method == "POST":
        try:
            username = request.POST.get("username")
            password = request.POST.get("password")

            user = authenticate(request, username=username, password=password)

            if user:
                auth_login(request, user)
                messages.success(request, f"Welcome back {username}")
                return redirect("home")
            else:
                messages.error(request, "Invalid credentials!")
                return redirect("login")

        except Exception as e:
            messages.error(request, "Login failed. Please try again.")
            return redirect("login")

    return render(request, "login.html")

# ---------------------- Logout View ----------------------
def user_logout(request):
    try:
        auth_logout(request)
        messages.success(request, "You have been logged out.")
    except Exception:
        messages.error(request, "Logout failed.")
    return redirect("home")
#-------------------------- user Profile -------------------------------

from django.contrib.auth import update_session_auth_hash
from django.http import JsonResponse



@login_required
def profile(request):
    user = request.user
    try:
        profile = user.profile
    except Profile.DoesNotExist:
        profile = Profile.objects.create(user=user)

    blogs = Blog.objects.filter(author=user).order_by('-created_at')
    categories = Category.objects.all()

    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

    if request.method == "POST":
        avatar = request.FILES.get('avatar')
        if avatar:
            profile.avatar = avatar

        bio = request.POST.get('bio', '')
        location = request.POST.get('location', '')
        profile.bio = bio
        profile.location = location

        username = request.POST.get('username', '').strip()
        if username and username != user.username:
            # Check if username already exists
            if User.objects.filter(username=username).exclude(pk=user.pk).exists():
                error = "Username already taken."
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error})
                messages.error(request, error)
                return redirect('profile')
            else:
                user.username = username

        current_password = request.POST.get('current_password', '')
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if current_password and new_password and confirm_password:
            if not user.check_password(current_password):
                error = "Current password is incorrect."
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error})
                messages.error(request, error)
                return redirect('profile')
            elif new_password != confirm_password:
                error = "New passwords do not match."
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error})
                messages.error(request, error)
                return redirect('profile')
            else:
                user.set_password(new_password)
                user.save()
                update_session_auth_hash(request, user)

        user.save()
        profile.save()

        if is_ajax:
            avatar_url = profile.avatar.url if profile.avatar else None
            return JsonResponse({
                'success': True,
                'avatar_url': avatar_url,
                'username': user.username,
            })
        else:
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')

    return render(request, 'profile.html', {
        'user': user,
        'profile': profile,
        'blogs': blogs,
        'categories': categories,
    })


@login_required
def blog_create(request):
    if request.method == 'POST':
        form = BlogForm(request.POST, request.FILES)
        if form.is_valid():
            blog = form.save(commit=False)
            blog.author = request.user
            blog.save()
            messages.success(request, "Blog created successfully.")
            return redirect('profile')
    else:
        form = BlogForm()
    return render(request, 'blog_create.html', {'form': form})

@login_required
def edit_blog(request, slug):
    blog = get_object_or_404(Blog, slug=slug, author=request.user)

    if request.method == 'POST':
        form = BlogForm(request.POST, request.FILES, instance=blog)
        if form.is_valid():
            form.save()
            messages.success(request, "Blog updated successfully.")
            return redirect('profile')
    else:
        form = BlogForm(instance=blog)

    return render(request, 'edit_blog.html', {
        'form': form,
        'blog': blog,
    })

@login_required
def delete_blog(request, slug):
    blog = get_object_or_404(Blog, slug=slug, author=request.user)

    if request.method == 'POST':
        blog.delete()
        messages.success(request, "Blog deleted successfully.")
        return redirect('profile')
    

    # Optional: ask for confirmation in a real project
    return render(request, 'confirm_delete.html' ,{'blog':blog})


# Password Reset
import random
from django.core.mail import send_mail
from .forms import ForgotPasswordEmailForm, OTPForm, ResetPasswordForm
# -------------------------------------------------------------------------------------

@never_cache
def forgot_password_request(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = ForgotPasswordEmailForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']

            try:
                user = User.objects.get(email=email)

                # Generate OTP
                otp = str(random.randint(100000, 999999))

                # Save to DB
                PasswordReset.objects.create(user=user, otp=otp)

                # Send email
                send_mail(
                    'Your Password Reset OTP',
                    f'Your OTP for password reset is: {otp}',
                    'anujkumarnirmal199@gmail.com',     # Must match EMAIL_HOST_USER
                    [user.email],
                    fail_silently=False,
                )

                # Optionally: store email in session
                request.session['reset_email'] = email

                messages.success(request, "OTP sent to your email.")
                return redirect('verify_otp')  # Make sure this URL exists
            except User.DoesNotExist:
                messages.error(request, "No user found with this email.")
    else:
        form = ForgotPasswordEmailForm()

    return render(request, 'forgot_password.html', {'form': form})

@never_cache
def verify_otp(request):
    form = OTPForm(request.POST or None)
    if request.method == 'POST':
        email = request.session.get('reset_email')
        otp = request.POST.get('otp')

        try:
            user = User.objects.get(email=email)
            otp_record = PasswordReset.objects.filter(user=user, otp=otp, is_used=False).last()

            if otp_record:
                # Mark OTP as used
                otp_record.is_used = True
                otp_record.save()

                # Optionally: log the user in or redirect to reset password page
                request.session['verified_user_id'] = user.id
                messages.success(request, "OTP verified. You can now reset your password.")
                return redirect('reset_password')  # Make sure this URL exists
            else:
                messages.error(request, "Invalid or expired OTP.")
        except User.DoesNotExist:
            messages.error(request, "Session expired. Please try again.")

    return render(request, 'verify_otp.html',{ 'form': form })

@never_cache
def reset_password(request):
    if request.user.is_authenticated:
        return redirect('profile')

    user_id = request.session.get('verified_user_id')
    if not user_id:
        messages.error(request, "Unauthorized access.")
        return redirect('forgot_password_request')

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('forgot_password_request')

    form = ResetPasswordForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            new_password = form.cleaned_data['new_password']
            confirm_password = form.cleaned_data['confirm_password']

            if new_password != confirm_password:
                messages.error(request, "Passwords do not match.")
            else:
                user.set_password(new_password)
                user.save()

                request.session.flush()  # Clear all session keys safely
                messages.success(request, "Password reset successfully. You can now log in.")
                return redirect('login')

    return render(request, 'reset_password.html', {'form': form})