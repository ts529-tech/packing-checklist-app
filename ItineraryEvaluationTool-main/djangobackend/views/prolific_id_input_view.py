from django.shortcuts import render
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.views.generic import View
from ..serializers.prolific_id_input_serializer import ProlificIdInputSerializer


class ProlificIdInputView(View):
    def get(self, request):
        return render(request, "prolific_id_input.html")

    def post(self, request):
        serializer = ProlificIdInputSerializer(data=request.POST)
        if serializer.is_valid():
            prolific_id: str = serializer.validated_data["prolific_id"]
            print(f"Prolific ID received: {prolific_id}")
            return HttpResponseRedirect(reverse("user_choice"))

        # If validation fails, re-render the form with errors
        return render(
            request,
            "prolific_id_input.html",
            {"errors": serializer.errors, "form_data": request.POST},
        )
