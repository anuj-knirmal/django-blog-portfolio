from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User 
from django.utils.text import slugify 
from ckeditor_uploader.fields import RichTextUploadingField

from django.db.models.signals import post_save
from django.dispatch import receiver



# Category
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name
    
# Blog    

class Blog(models.Model):
    
    # author   = models.CharField(max_length=200,null=True,blank=True)
    author   = models.ForeignKey(User,on_delete=models.SET_NULL,related_name='blog_author',null=True,blank=True)
    title    = models.CharField(max_length=200)
    body     = RichTextUploadingField(null=True , blank= True)
    content  = models.TextField() 
    category_new = models.ForeignKey(Category,on_delete=models.SET_NULL,null=True,blank=True) 
    slug     = models.SlugField(max_length=200,null=True,blank=True,unique=True)
    img    = models.ImageField(upload_to='blog' ,null=True,blank=True)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True,null=True)
    updated_at = models.DateTimeField(auto_now=True,null=True) 

    def __str__(self):
        return   f"{self.author} |  {self.title}  |  {self.created_at.date()} | {self.updated_at}"  
    
      # Auto-generate slug if not set
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            n = 1
            while Blog.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)
    
    
    
    
                          

# blog Comment

class Comment(models.Model):
    user  = models.ForeignKey(User,on_delete=models.SET_NULL,related_name='comment_author',null=True,blank=True)
    blog  = models.ForeignKey(Blog,on_delete=models.CASCADE,related_name='comment_blog',null=True,blank=True)
    comment = models.CharField(max_length=200,null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True,null=True)
    updated_at = models.DateTimeField(auto_now=True,null=True) 


    def __str__(self):
        return   f"{self.user} |  {self.blog}  |  {self.comment} | {self.created_at}"                        

# Reply Comment

class ReplyComment(models.Model):
    user  = models.ForeignKey(User,on_delete=models.SET_NULL,related_name='reply_comment_author',null=True,blank=True)
    comment = models.ForeignKey(Comment,on_delete=models.CASCADE,related_name='reply_comment',null=True,blank=True)
    reply_comment = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True,null=True)
    updated_at = models.DateTimeField(auto_now=True,null=True) 


    def __str__(self):
        return   f"{self.user} |  {self.comment}  |  {self.reply_comment} | {self.created_at}"
    
# Contact

class Contact(models.Model):
    name        = models.CharField(max_length=100)
    mobile      = models.CharField(max_length=12)
    email       = models.EmailField()
    address     = models.TextField()
    message     = models.TextField()
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True) 
    
    def __str__(self):
        return   f"{self.name}| {self.mobile}|{self.email}" 
    
    
    
    
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatar/', null=True, blank=True)
    bio = models.CharField(max_length=250 ,null= True, blank=True)
    location = models.CharField(max_length=255, null=True, blank=True)
    
    def __str__(self):
        return f'{self.user.username} Profile' 
        
        
class PasswordReset(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_resets')
    otp = models.CharField(max_length=6, )
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    
    def is_expired(self):
        expiration_time = self.created_at + timezone.timedelta(minutes=10)
        return timezone.now() > expiration_time

    def __str__(self):
        return f"OTP for {self.user.email} - {self.otp}"        



    
    
    
    
    
    
    
    
    
    