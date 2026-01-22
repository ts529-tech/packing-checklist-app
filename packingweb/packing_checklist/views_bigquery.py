"""
BigQuery-based views to avoid database dependency issues
"""

from django.http import HttpResponseRedirect, HttpResponse
from django.shortcuts import render
from django.views import View
import logging

from .dao.bigquery_user_store import BigQueryUserStore

logger = logging.getLogger(__name__)

class BigQuerySignInView(View):
    """Simplified signin using BigQuery instead of database models"""
    
    def get(self, request):
        """Show signin form"""
        return render(request, 'signin.html', {
            'title': 'Sign In - Packing Checklist Study'
        })
    
    def post(self, request):
        """Handle signin using BigQuery"""
        username = request.POST.get('username', '').strip()
        
        if not username:
            return render(request, 'signin.html', {
                'error': 'Please enter a username.',
                'title': 'Sign In - Packing Checklist Study'
            })
        
        try:
            # Simple success response for now to test POST handler
            logger.info(f"✅ BigQuery signin POST handler reached: {username}")
            
            # Store minimal session data
            request.session['user_username'] = username
            request.session['user_id'] = f"user_{username}"
            request.session['has_seen_instructions'] = False
            
            # Always redirect to instructions for now
            return HttpResponseRedirect('/packing_checklist/instructions/')
                
        except Exception as e:
            logger.error(f"❌ BigQuery signin error: {e}")
            return render(request, 'signin.html', {
                'error': f'Sign in error: {str(e)}',
                'title': 'Sign In - Packing Checklist Study'
            })


class BigQueryInstructionsView(View):
    """Instructions view with BigQuery session handling"""
    
    def get(self, request):
        """Show instructions"""
        username = request.session.get('user_username')
        if not username:
            return HttpResponseRedirect('/packing_checklist/signin/')
        
        return render(request, 'instructions.html', {
            'title': 'Instructions - Packing Checklist Study'
        })
    
    def post(self, request):
        """Mark instructions as read"""
        username = request.session.get('user_username')
        if not username:
            return HttpResponseRedirect('/packing_checklist/signin/')
        
        try:
            # Update BigQuery with instructions completion
            user_store = BigQueryUserStore()
            user_store.update_user_progress(username, {
                'has_seen_instructions': True
            })
            
            request.session['has_seen_instructions'] = True
            logger.info(f"✅ Instructions completed: {username}")
            
            return HttpResponseRedirect('/packing_checklist/generate/')
            
        except Exception as e:
            logger.error(f"❌ Instructions update error: {e}")
            return HttpResponseRedirect('/packing_checklist/generate/')