from rest_framework.generics import GenericAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import render, redirect
from django.core.cache import cache
from django.contrib import messages
from django.utils import timezone
from typing import Dict, Any
import json
from pathlib import Path
from django.http import JsonResponse

from .serializers.packing_serializer import (
    PackingInputSerializer,
    PackingRatingSerializer,
    ChecklistEditSerializer
)
from .adapters.packing_adapter import generate_packing_checklist, get_catalog_info, search_catalog_items
from .entities.input_entities import TravelType, Purpose, LuggageType, Activity, SpecialNeed, Accommodation
from .entities.output_entities import ChecklistItem
from .dao.bigquery_client import insert_packing_checklist_rating, insert_checklist_generation_event
# Removed database models - using session-only approach
# from .models import User, UserSession, ScenarioCompletion


class SignInView(APIView):
    """Handle user sign-in and registration"""
    
    def get(self, request):
        """Show sign-in page"""
        # For App Engine: Don't query existing users from in-memory database
        # Users are created on-demand during signin
        existing_users = []
        return render(request, 'signin.html', {
            'existing_users': existing_users
        })
    
    def post(self, request):
        """Handle sign-in/registration"""
        try:
            username = request.POST.get('username', '').strip()
            
            if not username:
                return render(request, 'signin.html', {
                    'error_message': 'Username is required'
                })
            
            # Ensure database tables exist (App Engine worker-safe)
            self._ensure_tables()
            
            # Get or create user (App Engine safe)
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'created_at': timezone.now()}
            )
            print(f"User created/found: {username}, created={created}")
        except Exception as e:
            print(f"Error in user creation: {e}")
            return render(request, 'signin.html', {
                'error_message': 'Authentication error. Please try again.'
            })
        
        try:
            # Update last active
            user.last_active = timezone.now()
            user.save()
            print(f"User saved successfully: {username}")
            
            # Set session
            request.session['user_id'] = user.id
            
            # Create or get user session (with table check)
            self._ensure_user_session_table()
            session, _ = UserSession.objects.get_or_create(
                user=user,
                defaults={
                    'is_stage1': not user.has_completed_stage1,
                    'scenario_number': user.current_scenario_count + 1
                }
            )
            print(f"User session created: stage1={session.is_stage1}")
            
            # Determine where to redirect
            print(f"Determining redirect for user: {username}")
            print(f"user.has_seen_instructions = {user.has_seen_instructions}")
            
            # Signin successful - return simple success response 
            print("Signin successful, returning basic response...")
            
            try:
                next_url = '/packing_checklist/instructions/' if not user.has_seen_instructions else '/packing_checklist/generate/'
                print(f"Signin complete: next_url={next_url}")
                
                # Return simplest possible success response
                from django.http import HttpResponse
                return HttpResponse(f"SUCCESS: Welcome {username}! Next: {next_url}", status=200)
                
            except Exception as response_error:
                print(f"❌ Response error: {response_error}")
                # Ultra-basic fallback
                from django.http import HttpResponse
                return HttpResponse("SUCCESS: Signin complete", status=200)
                
        except Exception as e:
            print(f"Error in user session handling: {e}")
            return render(request, 'signin.html', {
                'error_message': 'Session error. Please try again.'
            })
    
    def _ensure_tables(self):
        """Ensure database tables exist (App Engine worker-safe)"""
        try:
            from django.core.management import call_command
            from django.db import connection
            
            # Check if User table exists
            with connection.cursor() as cursor:
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='packing_checklist_user';")
                if not cursor.fetchone():
                    print("⚠️ User table missing, running migrations...")
                    call_command('migrate', 'packing_checklist', verbosity=0)
                    print("✅ User table migration complete")
        except Exception as e:
            print(f"⚠️ Table check error: {e}")
    
    def _ensure_user_session_table(self):
        """Ensure UserSession table exists"""
        try:
            from django.core.management import call_command
            from django.db import connection
            
            # Check if UserSession table exists
            with connection.cursor() as cursor:
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='packing_checklist_usersession';")
                if not cursor.fetchone():
                    print("⚠️ UserSession table missing, running migrations...")
                    call_command('migrate', 'packing_checklist', verbosity=0)
                    print("✅ UserSession table migration complete")
        except Exception as e:
            print(f"⚠️ UserSession table check error: {e}")


class InstructionsView(APIView):
    """Show instructions and handle consent"""
    
    def get(self, request):
        """Show instructions page - no signin required"""
        # Check if user has already seen instructions this session
        if request.session.get('has_seen_instructions', False):
            return redirect('packing_checklist:generate_checklist')
        
        return render(request, 'instructions.html')
    
    def post(self, request):
        """Handle consent form - no database required"""
        consent = request.POST.get('consent')
        
        if consent == 'agree':
            # Mark instructions as seen in session
            request.session['has_seen_instructions'] = True
            request.session['consent_timestamp'] = timezone.now().isoformat()
            return redirect('packing_checklist:generate_checklist')
        elif consent == 'decline':
            # User declined, clear session and show thank you
            request.session.flush()
            return render(request, 'instructions.html', {
                'declined': True,
                'message': 'Thank you for your time. You may close this window.'
            })
        else:
            return render(request, 'instructions.html', {
                'error_message': 'Please select an option to continue.'
            })


class PackingFormView(GenericAPIView):
    """Main packing checklist generation view - follows itinerary single_algo pattern"""
    serializer_class = PackingInputSerializer
    
    def get(self, request):
        """Return form interface for packing checklist generation"""
        # No authentication needed - use simple session tracking
        catalog_info = get_catalog_info()
        
        # Simple session-based data (no database) - handle case where sessions disabled
        try:
            saved_form_data = request.session.get('saved_form_data', {}) if hasattr(request, 'session') else {}
            saved_selected_items = request.session.get('saved_selected_items', []) if hasattr(request, 'session') else []
            current_scenario = request.session.get('current_scenario', 1) if hasattr(request, 'session') else 1
            has_completed_stage1 = request.session.get('has_completed_stage1', False) if hasattr(request, 'session') else False
            stage1_seed_data = request.session.get('stage1_seed_data', None) if hasattr(request, 'session') else None
        except:
            # Fallback if sessions not available (production mode)
            saved_form_data = {}
            saved_selected_items = []
            current_scenario = 1
            has_completed_stage1 = False
            stage1_seed_data = None
        
        # Determine current stage and scenario info
        stage_info = {
            'is_stage1': not has_completed_stage1,
            'current_scenario': current_scenario,
            'total_scenarios': 20,
            'stage1_complete': has_completed_stage1,
            'stage1_seed_data': stage1_seed_data
        }
        
        context = {
            'purposes': [(p.value, p.value) for p in Purpose],
            'luggage_types': [(l.value, l.value) for l in LuggageType],
            'activities': [(a.value, a.value) for a in Activity],
            'special_needs': [(s.value, s.value) for s in SpecialNeed],
            'accommodations': [(acc.value, acc.value) for acc in Accommodation],
            'catalog_info': catalog_info,
            'stage_info': stage_info,
            'saved_form_data': saved_form_data,
            'saved_selected_items': saved_selected_items,
            'stage1_seed_data': stage1_seed_data
        }
        return render(request, 'packing_form.html', context)
    
    def post(self, request):
        """Generate packing checklist using existing PackingChecklistAI system"""
        # No authentication required - use session for user tracking
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Convert to TravelRequest using existing adapter
        travel_request = serializer.to_travel_request()
        # Use session as user ID if available, otherwise use a default
        try:
            session_key = request.session.session_key if hasattr(request, 'session') else 'no-session'
            travel_request.user_id = f"session_{session_key}"
        except:
            travel_request.user_id = "session_anonymous"
        
        # Save form data to session for progress tracking (no database) - handle no sessions
        try:
            if hasattr(request, 'session'):
                request.session['saved_form_data'] = request.data
                current_scenario = request.session.get('current_scenario', 1)
                has_completed_stage1 = request.session.get('has_completed_stage1', False)
                is_stage1 = not has_completed_stage1
            else:
                current_scenario = 1
                has_completed_stage1 = False
                is_stage1 = True
        except:
            # Fallback if sessions not available (production mode)
            current_scenario = 1
            has_completed_stage1 = False
            is_stage1 = True
        
        # Generate checklist using existing PackingChecklistAI
        checklist = generate_packing_checklist(travel_request)
        
        # Save checklist ID to session if available
        try:
            if hasattr(request, 'session'):
                request.session['current_checklist_id'] = checklist.checklist_id
                request.session['current_scenario'] = current_scenario
        except:
            # Sessions not available in production
            pass
        
        # Cache checklist for rating later (serialize to avoid dataclass caching issues)
        cache.set(f"checklist_{checklist.checklist_id}", checklist.__dict__(), timeout=3600)
        
        # Log generation event to BigQuery (optional - can be disabled if needed)
        try:
            # Use actual username from form instead of session key
            username = request.data.get('username', 'anonymous_user')
            session_key = getattr(request.session, 'session_key', 'no_session') if hasattr(request, 'session') else 'no_session'
            user_id = username if username != 'anonymous_user' else f"session_{session_key}"
            
            insert_checklist_generation_event(
                user_id=user_id,
                checklist_id=checklist.checklist_id,
                algorithm=checklist.algorithm,
                context_json=json.dumps(travel_request.__dict__()),
                items_count=len(checklist.items),
                tasks_count=len(checklist.tasks),
                rules_activated=len(checklist.rule_activations)
            )
        except Exception as e:
            # Continue even if BigQuery logging fails
            print(f"BigQuery generation event failed: {e}")
            pass
        
        return Response({
            'success': True,
            'checklist': checklist.__dict__(),
            'message': f'Generated {len(checklist.items)} items and {len(checklist.tasks)} tasks',
            'stage_info': {
                'is_stage1': is_stage1,
                'scenario_number': current_scenario,
                'stage1_seed_data': request.session.get('stage1_seed_data', None) if hasattr(request, 'session') else None
            }
        })


# COMMENTED OUT - Rating functionality disabled per user request
# class PackingRatingView(GenericAPIView):
#     """User rating view - follows itinerary rating pattern"""
#     serializer_class = PackingRatingSerializer
#     
#     def get(self, request):
#         """Return rating interface"""
#         checklist_id = request.GET.get('checklist_id')
#         if not checklist_id:
#             return Response({'error': 'checklist_id required'}, status=400)
#             
#         checklist_data = cache.get(f"checklist_{checklist_id}")
#         if not checklist_data:
#             return Response({'error': 'Checklist not found or expired'}, status=404)
#             
#         return render(request, 'rating_interface.html', {
#             'checklist': checklist_data,
#             'checklist_id': checklist_id
#         })
#     
#     def post(self, request):
#         """Submit user rating - stores in BigQuery like itinerary tool"""
#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         
#         checklist_id = serializer.validated_data['checklist_id']
#         checklist_data = cache.get(f"checklist_{checklist_id}")
#         
#         if not checklist_data:
#             return Response({'error': 'Checklist not found or expired'}, status=404)
#         
#         # Insert rating into BigQuery (same pattern as itinerary tool)
#         insert_packing_checklist_rating(
#             user_id=serializer.validated_data.get('user_id', 'anonymous'),
#             checklist_id=checklist_id,
#             algorithm=checklist_data['algorithm'],
#             checklist_json=json.dumps(checklist_data),
#             overall_rating=serializer.validated_data['overall_rating'],
#             completeness_rating=serializer.validated_data['completeness_rating'],
#             relevance_rating=serializer.validated_data['relevance_rating'],
#             practicality_rating=serializer.validated_data['practicality_rating'],
#             user_comments=serializer.validated_data.get('user_comments', ''),
#             items_added_count=serializer.validated_data['items_added_count'],
#             items_removed_count=serializer.validated_data['items_removed_count'],
#             items_modified_count=serializer.validated_data['items_modified_count'],
#             context_json=json.dumps(checklist_data.get('context_summary', {}))
#         )
#         
#         return Response({'success': True, 'message': 'Rating submitted successfully'})


class ChecklistSubmissionView(APIView):
    """Submit final checklist with user selections and priorities to BigQuery"""
    
    def post(self, request, checklist_id):
        """Submit checklist with user-selected items and priorities to BigQuery"""
        # No authentication required - use session for user tracking
        checklist_data = cache.get(f"checklist_{checklist_id}")
        if not checklist_data:
            # Fallback: Create minimal checklist data from selected items for BigQuery submission
            # This allows drag-and-drop submissions even when cache fails (common on App Engine)
            checklist_data = {
                'checklist_id': checklist_id,
                'items': request.data.get('selected_items', []),
                'algorithm': 'PackingChecklistAI',
                'generation_time': None
            }
            print(f"WARNING: Cache miss for {checklist_id}, using fallback mode with {len(checklist_data['items'])} selected items")
        
        # Get session data for stage tracking (fallback for sessionless mode)
        try:
            session_data = request.session.get('user_session', {}) if hasattr(request, 'session') else {}
        except:
            session_data = {}
        
        # Get selected items from the frontend
        selected_items = request.data.get('selected_items', [])
        
        # Calculate statistics from actual data (more reliable than trusting frontend)
        total_selected_items = len(selected_items)
        items_packed = sum(1 for item in selected_items if item.get('packed', False))
        
        # Calculate selection statistics  
        # In fallback mode, we only know about selected items, so use them as baseline
        total_generated_items = len(checklist_data['items']) if checklist_data['items'] else total_selected_items
        selection_rate = (total_selected_items / total_generated_items * 100) if total_generated_items > 0 else 0
        
        # Analyze selection patterns by criticality
        criticality_stats = {'mandatory': 0, 'important': 0, 'recommended': 0, 'optional': 0}
        for item in selected_items:
            criticality = item.get('criticality', 'recommended')
            if criticality in criticality_stats:
                criticality_stats[criticality] += 1
        
        # Determine if this is Stage 1 (seed) submission - use request data or session fallback
        is_stage1 = request.data.get('is_stage1', True)  # Default to P0/Stage1
        scenario_number = session_data.get('scenario_number', 1)  # Default to first scenario
        
        # Create enhanced context for analytics
        enhanced_context = {
            **checklist_data.get('context_summary', {}),
            'submission_type': 'drag_drop_selection',
            'total_generated_items': total_generated_items,
            'total_selected_items': total_selected_items,
            'selection_rate_percent': round(selection_rate, 2),
            'items_packed': items_packed,
            'packed_rate_percent': round((items_packed / total_selected_items * 100) if total_selected_items > 0 else 0, 2),
            'criticality_selection': criticality_stats,
            'selected_items_details': selected_items,
            'interface_type': 'drag_and_drop_v2',
            'is_stage1': is_stage1,
            'scenario_number': scenario_number,
            'username': request.data.get('username', 'anonymous_user')
        }
        
        # Submit to BigQuery using the existing function
        from .dao.bigquery_client import insert_packing_checklist_rating
        insert_packing_checklist_rating(
            user_id=request.data.get('username', 'anonymous_user'),
            checklist_id=checklist_id,
            algorithm=checklist_data['algorithm'],
            checklist_json=json.dumps({
                **checklist_data,
                'user_selections': selected_items,
                'selection_summary': {
                    'total_selected': total_selected_items,
                    'selection_rate': selection_rate,
                    'criticality_breakdown': criticality_stats
                }
            }),
            overall_rating=5,  # Default since we're not collecting ratings
            completeness_rating=5,  # Default 
            relevance_rating=5,  # Default
            practicality_rating=5,  # Default
            user_comments=request.data.get('comments', f'Stage {"1" if is_stage1 else "2"} scenario {scenario_number}: {total_selected_items}/{total_generated_items} items'),
            items_added_count=0,  # Not applicable in drag-drop mode
            items_removed_count=total_generated_items - total_selected_items,  # Items not selected
            items_modified_count=total_selected_items,  # All selected items considered "modified" in this context
            context_json=json.dumps(enhanced_context)
        )
        
        # Scenario completion tracking disabled in production mode
        # (Would require session management and user authentication)
        
        # User progress tracking disabled in production mode
        # (Would require session management and user authentication)
        
        # Clear cache after successful submission to prevent conflicts
        cache.delete(f"checklist_{checklist_id}")
        
        # Simple completion message for production mode
        if is_stage1:
            next_message = "Stage 1 (P0) complete! Your seed ordering has been saved. Ready for next scenario."
        else:
            next_message = f"Scenario {scenario_number} complete! Ready for next scenario."
        
        return Response({
            'success': True, 
            'message': next_message,
            'stats': {
                'total_generated_items': total_generated_items,
                'total_selected_items': total_selected_items,
                'selection_rate': round(selection_rate, 2),
                'items_packed': items_packed,
                'criticality_breakdown': criticality_stats,
                'interface_used': 'drag_and_drop',
                'scenario_number': scenario_number,
                'is_stage1': is_stage1,
                'scenarios_completed': scenario_number,
                'scenarios_remaining': 19  # Production mode - simplified tracking
            }
        })


class SaveProgressView(APIView):
    """Save intermediate progress (drag-drop state) without submitting"""
    
    def post(self, request):
        """Save current drag-drop state to user session"""
        user = get_current_user(request)
        if not user:
            return Response({'error': 'Not authenticated'}, status=401)
        
        try:
            session = user.current_session
            selected_items = request.data.get('selected_items', [])
            session.set_selected_items(selected_items)
            
            return Response({
                'success': True,
                'message': 'Progress saved',
                'items_count': len(selected_items)
            })
        except UserSession.DoesNotExist:
            return Response({'error': 'No active session found'}, status=404)


class ChecklistEditView(APIView):
    """Edit checklist items - add, remove, adjust quantities"""
    
    def post(self, request, checklist_id):
        """Handle checklist modifications"""
        serializer = ChecklistEditSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        checklist_data = cache.get(f"checklist_{checklist_id}")
        if not checklist_data:
            return Response({'error': 'Checklist not found'}, status=404)
            
        action = serializer.validated_data['action']
        
        if action == 'add_item':
            # Add custom item to checklist data
            new_item_data = {
                'item_id': f"USER-{len(checklist_data['items'])+1:03d}",
                'name': serializer.validated_data['item_name'],
                'category': serializer.validated_data.get('category', 'PER'),
                'criticality': 'recommended',
                'quantity': serializer.validated_data.get('quantity', 1),
                'confidence': 1.0,
                'reasons': ['User added'],
                'user_added': True,
                'user_modified': False,
                'packed': False,
                'notes': ''
            }
            checklist_data['items'].append(new_item_data)
            
        elif action == 'remove_item':
            # Remove item from checklist
            item_id = serializer.validated_data['item_id']
            checklist_data['items'] = [item for item in checklist_data['items'] if item['item_id'] != item_id]
            
        elif action == 'adjust_quantity':
            # Adjust item quantity
            item_id = serializer.validated_data['item_id']
            new_quantity = serializer.validated_data['quantity']
            for item in checklist_data['items']:
                if item['item_id'] == item_id:
                    item['quantity'] = new_quantity
                    item['user_modified'] = True
                    break
                    
        elif action == 'toggle_packed':
            # Toggle packed status
            item_id = serializer.validated_data['item_id']
            for item in checklist_data['items']:
                if item['item_id'] == item_id:
                    item['packed'] = not item['packed']
                    break
                    
        elif action == 'add_notes':
            # Add notes to item
            item_id = serializer.validated_data['item_id']
            notes = serializer.validated_data.get('notes', '')
            for item in checklist_data['items']:
                if item['item_id'] == item_id:
                    item['notes'] = notes
                    break
        
        # Update cache
        cache.set(f"checklist_{checklist_id}", checklist_data, timeout=3600)
        
        return Response({
            'success': True,
            'checklist': checklist_data,
            'message': f'Action {action} completed'
        })


class ItemSearchView(APIView):
    """Search catalog items for adding to checklist"""
    
    def get(self, request):
        """Search existing catalog items"""
        query = request.GET.get('q', '')
        category = request.GET.get('category')
        
        if len(query) < 2:
            return Response({'items': []})
            
        results = search_catalog_items(query, category)
        return Response({'items': results})


class CatalogInfoView(APIView):
    """Get catalog information for UI"""
    
    def get(self, request):
        """Return catalog statistics and categories"""
        catalog_info = get_catalog_info()
        return Response(catalog_info)


class DestinationAutocompleteView(APIView):
    """Autocomplete endpoint for source and destination fields"""
    
    def get(self, request):
        """Return filtered destinations based on search query"""
        query = request.GET.get('q', '').strip().lower()
        
        if len(query) < 1:
            return JsonResponse({'destinations': []})
        
        # Load destinations data from AI engine
        ai_destinations_file = Path(__file__).parent.parent / "PackingChecklistAI-mb-check-1" / "data" / "contexts" / "destinations.json"
        
        try:
            if ai_destinations_file.exists():
                with open(ai_destinations_file, 'r') as f:
                    data = json.load(f)
                
                destinations = data.get('destinations', {})
                
                # Filter destinations based on query
                filtered_destinations = []
                for city_name, dest_data in destinations.items():
                    city = dest_data.get('city', city_name).lower()
                    country = dest_data.get('country', '').lower()
                    region = dest_data.get('region', '').lower()
                    
                    # Check if query matches city, country, or region
                    if (city.startswith(query) or 
                        country.startswith(query) or
                        region.startswith(query) or
                        query in city or 
                        query in country or
                        query in region):
                        
                        # Create display label 
                        display_parts = [dest_data.get('city', city_name)]
                        if region:
                            display_parts.append(region)
                        if country and country not in region.lower():
                            display_parts.append(dest_data['country'])
                        
                        filtered_destinations.append({
                            'value': dest_data.get('city', city_name),  # What gets submitted
                            'label': ', '.join(display_parts),  # What user sees
                            'country': dest_data.get('country', ''),
                            'region': region
                        })
                
                # Sort by relevance (exact matches first, then starts with, then contains)
                def sort_key(dest):
                    city_lower = dest['value'].lower()
                    if city_lower == query:
                        return 0  # Exact match
                    elif city_lower.startswith(query):
                        return 1  # Starts with query
                    else:
                        return 2  # Contains query
                
                filtered_destinations.sort(key=sort_key)
                
                # Limit to top 20 results
                return JsonResponse({
                    'destinations': filtered_destinations[:20],
                    'count': len(filtered_destinations),
                    'source': 'ai_engine'
                })
            else:
                # Fallback: return some common destinations if AI engine file not found
                fallback_destinations = [
                    {'value': 'Tokyo', 'label': 'Tokyo, Japan', 'country': 'Japan'},
                    {'value': 'Paris', 'label': 'Paris, France', 'country': 'France'},
                    {'value': 'London', 'label': 'London, United Kingdom', 'country': 'United Kingdom'},
                    {'value': 'New York', 'label': 'New York, United States', 'country': 'United States'},
                    {'value': 'Sydney', 'label': 'Sydney, Australia', 'country': 'Australia'}
                ]
                
                filtered = [dest for dest in fallback_destinations 
                           if query in dest['value'].lower() or query in dest['country'].lower()]
                
                return JsonResponse({
                    'destinations': filtered,
                    'source': 'fallback'
                })
                
        except Exception as e:
            return JsonResponse({
                'destinations': [],
                'error': f'Failed to load destinations: {str(e)}',
                'source': 'error'
            }, status=500)


def get_user_feedback_count(request):
    """Get the number of feedback submissions for a user"""
    username = request.GET.get('username', '').strip()
    
    if not username:
        return JsonResponse({'count': 0, 'message': 'No username provided'})
    
    try:
        # Use existing BigQuery helper function for consistency
        from .dao.bigquery_client import get_num_of_packing_ratings
        
        count = get_num_of_packing_ratings(username)
        
        return JsonResponse({
            'count': count,
            'username': username,
            'source': 'bigquery' if count >= 0 else 'fallback',
            'period': 'last_30_days'
        })
            
    except Exception as e:
        return JsonResponse({
            'count': 0,
            'error': f'Failed to get feedback count: {str(e)}',
            'username': username
        }, status=500)
