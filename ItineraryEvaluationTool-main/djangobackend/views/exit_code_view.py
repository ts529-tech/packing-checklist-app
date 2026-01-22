from django.shortcuts import redirect, render
from django.views.generic import View
from ..settings.app_config import PROLIFIC_EXIT_CODE


class ExitCodeView(View):
    def get(self, request):
        # Get the exit code from config
        exit_code = PROLIFIC_EXIT_CODE

        # Get user's prolific ID from session if available
        prolific_id = request.session.get("prolific_id", "Unknown")

        context = {
            "exit_code": exit_code,
            "prolific_id": prolific_id,
            "completion_message": "Thank you for participating in our study!",
        }

        return render(request, "exit_code.html", context)
