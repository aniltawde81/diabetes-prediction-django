from django.contrib import admin
from .models import Prediction

class PredictionAdmin(admin.ModelAdmin):
    list_display = ('user', 'glucose', 'bmi', 'age', 'result', 'date')
    list_filter = ('result', 'date')
    search_fields = ('user__username', 'result')
    ordering = ('-date',)

admin.site.register(Prediction, PredictionAdmin)

# 🔥 Custom Admin Titles
admin.site.site_header = "Diabetes AI Admin"
admin.site.site_title = "Admin Panel"
admin.site.index_title = "Welcome to Admin Dashboard"