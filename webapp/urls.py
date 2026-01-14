from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("tools/ai/", views.ai_tools_page, name="ai-tools"),
    path("login/", views.login_view, name="login"),
    path("signup/", views.signup_view, name="signup"),
    path("logout/", views.logout_view, name="logout"),

    path("pricing/", views.pricing, name="pricing"),

    # ======================
    #  TOOL ROUTES
    # ======================

    # PDF Tools
    path("tools/pdf-compressor/", views.pdf_compressor, name="pdf_compressor"),
    path("tools/pdf-merge/", views.pdf_merge, name="pdf_merge"),
    path("tools/pdf-splitter/", views.pdf_splitter, name="pdf_splitter"),
    path("tools/pdf-to-image/", views.pdf_to_image, name="pdf_to_image"),
    path("tools/pdf-to-word/", views.pdf_to_word, name="pdf_to_word"),
    path("tools/word-to-pdf/", views.word_to_pdf, name="word_to_pdf"),
    path("tools/image-to-pdf/", views.image_to_pdf, name="image_to_pdf"),

    # Image Tools
    path("tools/bg-remover/", views.bg_remover, name="bg_remover"),
    path("tools/image-compressor/", views.image_compressor, name="image_compressor"),
    path("tools/image-cropper/", views.image_cropper, name="image_cropper"),
    path("tools/image-enhancer/", views.image_enhancer, name="image_enhancer"),
    path("tools/image-resizer/", views.image_resizer, name="image_resizer"),

    # Video Tools
    path("tools/video-compressor/", views.video_compressor, name="video_compressor"),
    path("tools/video-to-mp3/", views.video_to_mp3, name="video_to_mp3"),

    # AI Tools (Premium)
    path("tools/blog-writer/", views.blog_writer, name="blog_writer"),
    path("tools/chatbot/", views.chatbot, name="chatbot"),
    path("tools/logo-generator/", views.logo_generator, name="logo_generator"),
    path("tools/product-description/", views.product_description, name="product_description"),
    path("tools/resume-builder/", views.resume_builder, name="resume_builder"),
    path("tools/post-generator/", views.post_generator, name="post_generator"),

    # Utility Tools
    path("tools/base64/", views.base64_tool, name="base64_tool"),
    path("tools/json-formatter/", views.json_formatter, name="json_formatter"),
    path("tools/text-case/", views.text_case, name="text_case"),
    path("tools/qr-generator/", views.qr_generator, name="qr_generator"),
    path("tools/url-encoder/", views.url_encoder, name="url_encoder"),
]
