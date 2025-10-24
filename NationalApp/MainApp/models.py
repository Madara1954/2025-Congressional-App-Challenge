from django.db import models
from django.utils.translation import gettext_lazy as _

class Language(models.Model):
    """Model for storing supported languages"""
    name = models.CharField(_("Language Name"), max_length=100)
    code = models.CharField(_("Language Code"), max_length=10, unique=True)
    flag_image = models.ImageField(_("Flag Image"), upload_to='languages/flags/', blank=True, null=True)
    is_active = models.BooleanField(_("Active"), default=True)
    
    def __str__(self):
        return self.name

class Country(models.Model):
    """Model for storing country information"""
    name = models.CharField(_("Country Name"), max_length=100)
    code = models.CharField(_("Country Code"), max_length=10, unique=True)
    flag_image = models.ImageField(_("Flag Image"), upload_to='countries/flags/', blank=True, null=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Countries"

class RightsCategory(models.Model):
    """Model for categorizing different types of rights"""
    name = models.CharField(_("Category Name"), max_length=100)
    description = models.TextField(_("Description"), blank=True)
    icon = models.ImageField(_("Icon"), upload_to='categories/icons/', blank=True, null=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Rights Categories"

class RightsInformation(models.Model):
    """Model for storing rights information for each country and category"""
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='rights')
    category = models.ForeignKey(RightsCategory, on_delete=models.CASCADE, related_name='rights')
    title = models.CharField(_("Title"), max_length=200)
    content = models.TextField(_("Content"))
    source = models.CharField(_("Source"), max_length=255, blank=True)
    last_updated = models.DateField(_("Last Updated"), auto_now=True)
    
    def __str__(self):
        return f"{self.title} ({self.country.name})"
    
    class Meta:
        verbose_name_plural = "Rights Information"
        unique_together = ('country', 'category')

class RightsTranslation(models.Model):
    """Model for storing translations of rights information"""
    rights = models.ForeignKey(RightsInformation, on_delete=models.CASCADE, related_name='translations')
    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    translated_title = models.CharField(_("Translated Title"), max_length=200)
    translated_content = models.TextField(_("Translated Content"))
    translator = models.CharField(_("Translator"), max_length=100, blank=True)
    
    def __str__(self):
        return f"{self.rights.title} ({self.language.name})"
    
    class Meta:
        verbose_name_plural = "Rights Translations"
        unique_together = ('rights', 'language')

class CommonPhrase(models.Model):
    """Model for storing common phrases for each country"""
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='phrases')
    category = models.ForeignKey(RightsCategory, on_delete=models.CASCADE, related_name='phrases', null=True, blank=True)
    phrase_text = models.TextField(_("Phrase Text"))
    context = models.CharField(_("Context"), max_length=200, blank=True)
    
    def __str__(self):
        return self.phrase_text[:50]

class PhraseTranslation(models.Model):
    """Model for storing translations of common phrases"""
    phrase = models.ForeignKey(CommonPhrase, on_delete=models.CASCADE, related_name='translations')
    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    translated_text = models.TextField(_("Translated Text"))
    
    def __str__(self):
        return f"{self.phrase.phrase_text[:30]} ({self.language.name})"
    
    class Meta:
        unique_together = ('phrase', 'language')

class UserProfile(models.Model):
    """Model for storing user preferences"""
    user = models.OneToOneField('auth.User', on_delete=models.CASCADE, related_name='profile')
    preferred_language = models.ForeignKey(Language, on_delete=models.SET_NULL, null=True, blank=True)
    current_country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return self.user.username