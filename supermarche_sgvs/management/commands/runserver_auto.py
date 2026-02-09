import os
import sys
import webbrowser
from django.core.management.commands.runserver import Command as RunserverCommand

class Command(RunserverCommand):
    help = 'Runs the server and automatically opens the browser to the login page'

    def handle(self, *args, **options):
       
        super().handle(*args, **options)

        
        url = 'http://127.0.0.1:8000'
        webbrowser.open(url)
        self.stdout.write(self.style.SUCCESS(f'Opened browser to {url}'))
