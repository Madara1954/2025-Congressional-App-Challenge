from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView, DetailView, TemplateView
from django.utils.translation import activate, get_language
from django.urls import reverse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.conf import settings

from .models import (
    Language, Country, RightsCategory, RightsInformation,
    RightsTranslation, CommonPhrase, PhraseTranslation, UserProfile
)

# Translation API integration (placeholder for actual API implementation)
def translate_text(text, source_language, target_language):
    # This function would integrate with a translation API like Google Translate
    # For now, we'll return the original text as a placeholder
    return f"[Translation from {source_language} to {target_language}]: {text}"

class TranslatorPageView(TemplateView):
    """View for the standalone translator page"""
    template_name = 'translator.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['languages'] = Language.objects.filter(is_active=True)
        context['current_language'] = get_language()
        return context

class HomePageView(TemplateView):
    """View for the homepage with language selection"""
    template_name = 'Homepage.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['languages'] = Language.objects.filter(is_active=True)
        context['current_language'] = get_language()
        return context
    
    def post(self, request, *args, **kwargs):
        # Handle language selection
        language_code = request.POST.get('language')
        if language_code:
            activate(language_code)
            # If user is logged in, update their profile
            if request.user.is_authenticated:
                profile, created = UserProfile.objects.get_or_create(user=request.user)
                language = Language.objects.filter(code=language_code).first()
                if language:
                    profile.preferred_language = language
                    profile.save()
            
            # Redirect to countries page
            return redirect('country_selection')
        return self.get(request, *args, **kwargs)

class CountrySelectionView(ListView):
    """View for selecting a country"""
    model = Country
    template_name = 'country_selection.html'
    context_object_name = 'countries'
    
    def post(self, request, *args, **kwargs):
        # Handle country selection
        country_id = request.POST.get('country')
        if country_id:
            # If user is logged in, update their profile
            if request.user.is_authenticated:
                profile, created = UserProfile.objects.get_or_create(user=request.user)
                country = get_object_or_404(Country, id=country_id)
                profile.current_country = country
                profile.save()
            
            # Redirect to rights categories page
            return redirect('rights_categories', country_id=country_id)
        return self.get(request, *args, **kwargs)

class RightsCategoryListView(ListView):
    """View for displaying rights categories for a specific country"""
    model = RightsCategory
    template_name = 'rights_categories.html'
    context_object_name = 'categories'
    
    def get_queryset(self):
        # Filter categories that have rights information for the selected country
        country_id = self.kwargs.get('country_id')
        country = get_object_or_404(Country, id=country_id)
        return RightsCategory.objects.filter(rights__country=country).distinct()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        country_id = self.kwargs.get('country_id')
        context['country'] = get_object_or_404(Country, id=country_id)
        return context

class RightsInformationView(DetailView):
    """View for displaying specific rights information"""
    model = RightsInformation
    template_name = 'rights_information.html'
    context_object_name = 'rights_info'
    
    def get_object(self):
        country_id = self.kwargs.get('country_id')
        category_id = self.kwargs.get('category_id')
        return get_object_or_404(RightsInformation, 
                               country_id=country_id, 
                               category_id=category_id)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        rights_info = self.get_object()
        current_language = get_language()
        
        # Get translation if available
        translation = RightsTranslation.objects.filter(
            rights=rights_info,
            language__code=current_language
        ).first()
        
        if translation:
            context['translated_title'] = translation.translated_title
            context['translated_content'] = translation.translated_content
        else:
            # If no translation is available, use original content
            context['translated_title'] = rights_info.title
            context['translated_content'] = rights_info.content
        
        # Get common phrases for this country and category
        context['common_phrases'] = CommonPhrase.objects.filter(
            country_id=self.kwargs.get('country_id'),
            category_id=self.kwargs.get('category_id')
        )
        
        return context

class TranslatorView(View):
    """View for handling real-time translation"""
    def post(self, request, *args, **kwargs):
        text = request.POST.get('text')
        source_language = request.POST.get('source_language')
        target_language = request.POST.get('target_language')
        
        if not all([text, source_language, target_language]):
            return JsonResponse({
                'success': False,
                'message': 'Missing parameters'
            })
        
        translated_text = translate_text(text, source_language, target_language)
        
        return JsonResponse({
            'success': True,
            'translated_text': translated_text
        })

class CommonPhrasesView(ListView):
    """View for displaying common phrases for a specific country"""
    model = CommonPhrase
    template_name = 'common_phrases.html'
    context_object_name = 'phrases'
    
    def get_queryset(self):
        country_id = self.kwargs.get('country_id')
        category_id = self.kwargs.get('category_id', None)
        
        if category_id:
            return CommonPhrase.objects.filter(
                country_id=country_id, 
                category_id=category_id
            )
        return CommonPhrase.objects.filter(country_id=country_id)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        country_id = self.kwargs.get('country_id')
        context['country'] = get_object_or_404(Country, id=country_id)
        
        category_id = self.kwargs.get('category_id', None)
        if category_id:
            context['category'] = get_object_or_404(RightsCategory, id=category_id)
        
        # Prepare translations for all phrases
        current_language = get_language()
        phrases_translations = {}
        
        for phrase in self.get_queryset():
            translation = PhraseTranslation.objects.filter(
                phrase=phrase,
                language__code=current_language
            ).first()
            
            if translation:
                phrases_translations[phrase.id] = translation.translated_text
            else:
                phrases_translations[phrase.id] = phrase.phrase_text
        
        context['phrases_translations'] = phrases_translations
        return context

class UserProfileView(LoginRequiredMixin, TemplateView):
    """View for user profile and preferences"""
    template_name = 'user_profile.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        context['profile'] = profile
        context['languages'] = Language.objects.filter(is_active=True)
        context['countries'] = Country.objects.all()
        return context
    
    def post(self, request, *args, **kwargs):
        # Update user preferences
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        
        language_id = request.POST.get('language')
        if language_id:
            profile.preferred_language = get_object_or_404(Language, id=language_id)
        
        country_id = request.POST.get('country')
        if country_id:
            profile.current_country = get_object_or_404(Country, id=country_id)
        
        profile.save()
        
        # Activate selected language
        if profile.preferred_language:
            activate(profile.preferred_language.code)
        
        return redirect('user_profile')