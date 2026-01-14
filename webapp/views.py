from subscriptions.access import has_premium
from django.shortcuts import redirect

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from subscriptions.models import Subscription, Plan, UsageCounter
from subscriptions.utils import reset_daily_usage, enforce_daily_limit, increment_usage
from subscriptions.utils import reset_daily_usage, get_remaining_uses


# =========================
# PRICING
# =========================
def pricing(request):
    return render(request, "pricing.html")

# =========================
# Helper: Assign Free Plan
# =========================
def ensure_free_plan(user):
    free_plan = Plan.objects.filter(name__iexact="Free").first()
    Subscription.objects.get_or_create(user=user, defaults={"plan": free_plan})
    UsageCounter.objects.get_or_create(user=user)

# =========================
# Helper: Premium Check
# =========================
def require_premium(user):
    sub = Subscription.objects.filter(user=user).select_related("plan").first()
    return sub and sub.plan and sub.plan.name.lower() != "free"

# =========================
# AUTH
# =========================
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            ensure_free_plan(user)
            return redirect("dashboard")

        messages.error(request, "Invalid username or password")

    return render(request, "New folder/login.html")

def signup_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        from django.contrib.auth.models import User

        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("signup")

        user = User.objects.create_user(username=username, email=email, password=password)
        ensure_free_plan(user)

        messages.success(request, "Account created successfully. Please login.")
        return redirect("login")

    return render(request, "New folder/signup.html")

def logout_view(request):
    logout(request)
    return redirect("login")

# =========================
# DASHBOARD
# =========================
def dashboard(request):
    subscription = None
    remaining_uses = None

    if request.user.is_authenticated:
        subscription = Subscription.objects.filter(user=request.user).select_related("plan").first()

        counter = reset_daily_usage(request.user)
        remaining_uses = get_remaining_uses(counter, limit=10)

    pdf_tools = [
        {"title": "PDF Compressor", "desc": "Compress PDF size", "url": "/tools/pdf-compressor/"},
        {"title": "PDF Splitter", "desc": "Split PDF pages", "url": "/tools/pdf-splitter/"},
        {"title": "PDF Merger", "desc": "Merge PDF files", "url": "/tools/pdf-merge/"},
        {"title": "PDF to Word", "desc": "Convert PDF to Word", "url": "/tools/pdf-to-word/"},
        {"title": "PDF to Image", "desc": "Convert PDF to images", "url": "/tools/pdf-to-image/"},
        {"title": "Word to PDF", "desc": "Convert Word to PDF", "url": "/tools/word-to-pdf/"},
    ]

    image_tools = [
        {"title": "BG Remover", "desc": "Remove background", "url": "/tools/bg-remover/"},
        {"title": "Image Compressor", "desc": "Compress images", "url": "/tools/image-compressor/"},
        {"title": "Image Resizer", "desc": "Resize images", "url": "/tools/image-resizer/"},
        {"title": "Image Enhancer", "desc": "Enhance clarity", "url": "/tools/image-enhancer/"},
        {"title": "Image Cropper", "desc": "Crop images", "url": "/tools/image-cropper/"},
        {"title": "Image to PDF", "desc": "Convert images to PDF", "url": "/tools/image-to-pdf/"},
    ]

    ai_tools = [
        {"title": "Blog Writer", "desc": "AI blog generator", "url": "/tools/blog-writer/"},
        {"title": "Chatbot", "desc": "AI assistant", "url": "/tools/chatbot/"},
        {"title": "Logo Generator", "desc": "Create logos", "url": "/tools/logo-generator/"},
        {"title": "Product Description", "desc": "Generate product copy", "url": "/tools/product-description/"},
        {"title": "Resume Builder", "desc": "Create resume", "url": "/tools/resume-builder/"},
        {"title": "Post Generator", "desc": "Create social posts", "url": "/tools/post-generator/"},
    ]

    utility_tools = [
        {"title": "QR Generator", "desc": "Generate QR Codes", "url": "/tools/qr-generator/"},
        {"title": "Base64 Tool", "desc": "Encode / Decode", "url": "/tools/base64/"},
        {"title": "Text Case Converter", "desc": "UPPER / lower / Title", "url": "/tools/text-case/"},
        {"title": "URL Encoder", "desc": "Encode URLs", "url": "/tools/url-encoder/"},
        {"title": "JSON Formatter", "desc": "Beautify JSON", "url": "/tools/json-formatter/"},
        {"title": "Video Compressor", "desc": "Compress video", "url": "/tools/video-compressor/"},
        {"title": "Video to MP3", "desc": "Extract audio", "url": "/tools/video-to-mp3/"},
    ]

    context = {
        "subscription": subscription,
        "remaining_uses": remaining_uses,
        "pdf_tools": pdf_tools,
        "image_tools": image_tools,
        "ai_tools": ai_tools,
        "utility_tools": utility_tools,
    }

    return render(request, "dashboard.html", context)

# =========================
# TOOL ACCESS CORE
# =========================
def render_tool(request, template, premium=False):

    if not request.user.is_authenticated:
        return redirect("login")

    if premium and not require_premium(request.user):
        return redirect("pricing")

    block = enforce_daily_limit(request, limit=10)
    if block:
        return block

    increment_usage(request.user)

    return render(request, template)

# =========================
# AI TOOLS PAGE (NEW)
# =========================
@login_required
def ai_tools_page(request):
    if not require_premium(request.user):
        return redirect("pricing")

    block = enforce_daily_limit(request, limit=10)
    if block:
        return block

    increment_usage(request.user)

    return render(request, "tools/ai_tools.html")

# =========================
# TOOLS ROUTES
# =========================

# PDF
@login_required
def pdf_compressor(request): return render_tool(request, "tools/pdf_compressor.html")
@login_required
def pdf_merge(request): return render_tool(request, "tools/pdf_merge.html")
@login_required
def pdf_splitter(request): return render_tool(request, "tools/pdf_splitter.html")
@login_required
def pdf_to_image(request): return render_tool(request, "tools/pdf_to_image.html")
@login_required
def pdf_to_word(request): return render_tool(request, "tools/pdf_to_word.html")
@login_required
def word_to_pdf(request): return render_tool(request, "tools/word_to_pdf.html")
@login_required
def image_to_pdf(request): return render_tool(request, "tools/image_to_pdf.html")

# IMAGE
@login_required
def bg_remover(request): return render_tool(request, "tools/bg_remover.html")
@login_required
def image_compressor(request): return render_tool(request, "tools/image_compressor.html")
@login_required
def image_cropper(request): return render_tool(request, "tools/image_cropper.html")
@login_required
def image_enhancer(request): return render_tool(request, "tools/image_enhancer.html")
@login_required
def image_resizer(request): return render_tool(request, "tools/image_resizer.html")

# VIDEO
@login_required
def video_compressor(request): return render_tool(request, "tools/video_compressor.html")
@login_required
def video_to_mp3(request): return render_tool(request, "tools/video_to_mp3.html")

# AI PREMIUM
@login_required
def blog_writer(request): return render_tool(request, "tools/blog_writer.html")
@login_required
def chatbot(request): return render_tool(request, "tools/chatbot.html")
@login_required
def logo_generator(request): return render_tool(request, "tools/logo_generator.html")
@login_required
def product_description(request): return render_tool(request, "tools/product_description.html")
@login_required
def resume_builder(request): return render_tool(request, "tools/resume_builder.html")
@login_required
def post_generator(request): return render_tool(request, "tools/post_generator.html")

# UTILITY
@login_required
def base64_tool(request): return render_tool(request, "tools/base64.html")
@login_required
def json_formatter(request): return render_tool(request, "tools/json_formatter.html")
@login_required
def text_case(request): return render_tool(request, "tools/text_case.html")
@login_required
def qr_generator(request): return render_tool(request, "tools/qr_generator.html")
@login_required
def url_encoder(request): return render_tool(request, "tools/url_encoder.html")
