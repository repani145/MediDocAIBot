from django.shortcuts import render
from django.views import View
from .utils.utils import DocumentTextExtractor, get_clean_collection_name
from .rag_engine import RAGEngine
from .models import Document
from django.http import JsonResponse

# Create your views here.
class HomeView:
    def home(request):
        return render(request, 'index.html')

class UploadView(View):

    # def get(self, request):
    #     return render(request, 'upload.html')
    def post(self, request):
        context = {
            "message": "",
            'success': 1,
            "data": []
        }
        uploaded_file = request.FILES['file']
        COLLECTION_NAME = get_clean_collection_name(uploaded_file.name)
        try:
            rag_engine = RAGEngine(collection_name=COLLECTION_NAME)
        # rag = RAGEngine(collection_name="hospital_docs")
            rag_engine.index_uploaded_file(uploaded_file)
            Document.objects.create(
                title=uploaded_file.name,
                collection_name=COLLECTION_NAME
            )
        except ValueError as e:
            return JsonResponse({
                'message': str(e),
                'success': 0,
                'data': []
            })

        return JsonResponse({
            'message': 'File uploaded successfully!',
            'success': 1,
            'data': []
        })


class ALLCollectionsView(View):
    def get(self, request):
        collections = (
            Document.objects
            .values_list('collection_name', flat=True)
            .distinct()
        )

        data = [{"name": c} for c in collections if c]
        if not data:
            data = [{"name": "No collections found"}]

        return JsonResponse(data, safe=False)

import json
import json
from django.http import JsonResponse
from django.views import View
# from rag.rag_engine import RAGEngine


# class QueryView(View):
#     def post(self, request):
#         context = {
#             "message": "Query answered successfully!",
#             "success": 1,
#             "data": []
#         }

#         # ---- Parse JSON ----
#         try:
#             body = json.loads(request.body.decode("utf-8"))
#         except json.JSONDecodeError:
#             context["message"] = "Invalid JSON body"
#             context["success"] = 0
#             return JsonResponse(context, status=400)

#         question = body.get("query", "").strip()
#         collection_name = body.get("collection_name", "").strip()

#         print("Collection Name in QueryView:", collection_name)
#         print("Question in QueryView:", question)

#         # ---- Validation ----
#         if not question or not collection_name:
#             context["message"] = "Question and collection name are required."
#             context["success"] = 0
#             return JsonResponse(context, status=400)

#         # ---- RAG Execution ----
#         try:
#             rag_engine = RAGEngine(collection_name=collection_name)

#             answer = ""
#             for token in rag_engine.ask(question, top_k=2):
#                 answer += token

#             print("Generated Answer:", answer)

#             context["data"].append({
#                 "answer": answer
#             })

#         except Exception as e:
#             context["message"] = str(e)
#             context["success"] = 0
#             return JsonResponse(context, status=500)

#         return JsonResponse(context, status=200)

from .utils.chat_storage import load_chat, save_chat

class QueryView(View):
    def post(self, request):
        body = json.loads(request.body.decode("utf-8"))
        question = body.get("query")
        collection_name = body.get("collection_name")

        rag_engine = RAGEngine(collection_name=collection_name)

        answer = ""
        for token in rag_engine.ask(question, top_k=2):
            answer += token

        # 🔹 Load existing chat
        chat = load_chat(collection_name)

        # 🔹 Append new messages
        chat.append({"role": "user", "text": question})
        chat.append({"role": "bot", "text": answer})

        # 🔹 Save chat
        save_chat(collection_name, chat)

        return JsonResponse({
            "success": 1,
            "data": {
                "answer": answer
            }
        })

from .utils.chat_storage import load_chat

class ChatHistoryView(View):
    def get(self, request, collection_name):
        chat = load_chat(collection_name)
        return JsonResponse({
            "success": 1,
            "data": chat
        })
