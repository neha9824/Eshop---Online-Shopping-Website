from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
from django.contrib import messages
from django.utils.timezone import now
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import *

# Signal handler when a user logs in
@receiver(user_logged_in)
def user_logged_in_handler(sender, request, user, **kwargs):
    # Add a success message to be displayed in the UI
    messages.success(request, f'Welcome, {user.username}! You have logged in successfully.')
    print(f"User {user.username} logged in at {now()}")

# Signal handler when a user logs out
@receiver(user_logged_out)
def user_logged_out_handler(sender, request, user, **kwargs):
    # Add a message for logging out
    messages.info(request, f'Goodbye, {user.username}! You have logged out successfully.')
    print(f"User {user.username} logged out at {now()}")
    
    
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.userprofile.save()
    



