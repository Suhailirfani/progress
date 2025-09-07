
# Register your models here.
from django.contrib import admin
from .models import *

admin.site.register(CustomUser)
admin.site.register(Student)
admin.site.register(Teacher)
admin.site.register(Stream)
admin.site.register(ClassRoom)
admin.site.register(Subject)
admin.site.register(Mark)
