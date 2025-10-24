from django.urls import path
from . import views

urlpatterns = [
    # Homepage with language selection
    path('', views.HomePageView.as_view(), name='homepage'),
    
    # Country selection
    path('countries/', views.CountrySelectionView.as_view(), name='country_selection'),
    
    # Rights categories for a specific country
    path('countries/<int:country_id>/rights/', 
         views.RightsCategoryListView.as_view(), 
         name='rights_categories'),
    
    # Specific rights information
    path('countries/<int:country_id>/rights/<int:category_id>/', 
         views.RightsInformationView.as_view(), 
         name='rights_information'),
    
    # Common phrases for a specific country
    path('countries/<int:country_id>/phrases/', 
         views.CommonPhrasesView.as_view(), 
         name='common_phrases'),
    
    # Common phrases for a specific country and category
    path('countries/<int:country_id>/phrases/<int:category_id>/', 
         views.CommonPhrasesView.as_view(), 
         name='category_phrases'),
    
    # Translation API endpoint
    path('translate/', views.TranslatorView.as_view(), name='translate'),
    
    # Standalone Translator Page
    path('translator/', views.TranslatorPageView.as_view(), name='translator_page'),
    
    # User profile and preferences
    path('profile/', views.UserProfileView.as_view(), name='user_profile'),
]