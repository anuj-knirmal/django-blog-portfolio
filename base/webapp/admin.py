
from django.contrib import admin

# Register your models here.
from .models import Blog, Comment,ReplyComment,Contact,Category,Profile


admin.site.register(Blog)
admin.site.register(Comment)
admin.site.register(ReplyComment)
admin.site.register(Contact)
admin.site.register(Category)
admin.site.register(Profile)

