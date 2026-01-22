from django.urls import path
from . import views
from . import views_bigquery

app_name = 'packing_checklist'

urlpatterns = [
    # Simple instructions flow - no signin required
    path('instructions/', views.InstructionsView.as_view(), name='instructions'),
    
    # Main generation endpoint - back to original working version
    path('generate/', views.PackingFormView.as_view(), name='generate_checklist'),
    
    # COMMENTED OUT - Rating endpoint disabled per user request
    # path('rate/', views.PackingRatingView.as_view(), name='rate_checklist'),
    
    # Submit final checklist to BigQuery
    path('submit/<str:checklist_id>/', views.ChecklistSubmissionView.as_view(), name='submit_checklist'),
    
    # Save progress without submitting
    path('save-progress/', views.SaveProgressView.as_view(), name='save_progress'),
    
    # Edit checklist items
    path('edit/<str:checklist_id>/', views.ChecklistEditView.as_view(), name='edit_checklist'),
    
    # Search catalog items
    path('search/', views.ItemSearchView.as_view(), name='search_items'),
    
    # Catalog information
    path('catalog/', views.CatalogInfoView.as_view(), name='catalog_info'),
    
    # Destination autocomplete
    path('destinations/', views.DestinationAutocompleteView.as_view(), name='destination_autocomplete'),
    
    # User feedback count
    path('user-feedback-count/', views.get_user_feedback_count, name='user_feedback_count'),
]