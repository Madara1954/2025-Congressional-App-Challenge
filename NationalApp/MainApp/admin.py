from django.contrib import admin
from .models import (
    Language, Country, RightsCategory, RightsInformation,
    RightsTranslation, CommonPhrase, PhraseTranslation, UserProfile
)

class LanguageAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'code')

class CountryAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')

class RightsCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)

class RightsTranslationInline(admin.TabularInline):
    model = RightsTranslation
    extra = 1

class RightsInformationAdmin(admin.ModelAdmin):
    list_display = ('title', 'country', 'category', 'last_updated')
    list_filter = ('country', 'category', 'last_updated')
    search_fields = ('title', 'content')
    inlines = [RightsTranslationInline]

class PhraseTranslationInline(admin.TabularInline):
    model = PhraseTranslation
    extra = 1

class CommonPhraseAdmin(admin.ModelAdmin):
    list_display = ('phrase_text', 'country', 'category', 'context')
    list_filter = ('country', 'category')
    search_fields = ('phrase_text', 'context')
    inlines = [PhraseTranslationInline]

class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'preferred_language', 'current_country')
    list_filter = ('preferred_language', 'current_country')
    search_fields = ('user__username',)

# Register models
admin.site.register(Language, LanguageAdmin)
admin.site.register(Country, CountryAdmin)
admin.site.register(RightsCategory, RightsCategoryAdmin)
admin.site.register(RightsInformation, RightsInformationAdmin)
admin.site.register(CommonPhrase, CommonPhraseAdmin)
admin.site.register(UserProfile, UserProfileAdmin)