# SootheU Django REST Framework - Comprehensive Code Audit Report

**Date:** May 11, 2026  
**Project:** SootheU Backend - Mental Health Application  
**Framework:** Django REST Framework with JWT Authentication

---

## Executive Summary

The SootheU application is a well-structured Django REST Framework project with 20 feature apps implementing a comprehensive mental health platform. The architecture demonstrates good separation of concerns and includes essential features like appointment booking, therapist management, payment processing, and mood tracking. However, there are several critical issues requiring immediate attention, particularly around missing features, validation gaps, security concerns, and database performance optimizations.

---

## 1. CRITICAL ISSUES

### 1.1 Missing User Profile Update Endpoint

**File:** [features/users/urls.py](features/users/urls.py) and [features/users/views.py](features/users/views.py)

**Issue:** There is no endpoint for clients or therapists to update their user profile information (name, email). The `UserUpdateSerializer` exists but no view exposes it.

**Impact:** Users cannot update their profile information after registration, severely limiting UX.

**Fix:**
```python
# Add to features/users/urls.py
path("profile/", UserProfileView.as_view(), name="user-profile"),

# Add view in features/users/views.py
class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserReadSerializer(request.user)
        return Response(serializer.data)
    
    def put(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserReadSerializer(serializer.instance).data)
```

---

### 1.2 Missing Account Deletion Feature

**Issue:** No endpoint to delete user accounts. This is a legal requirement under GDPR and other privacy regulations.

**Impact:** Users cannot request data deletion, exposing the app to legal liability.

**Fix:** Implement account deletion with data retention options in [features/users/views.py](features/users/views.py):
```python
class DeleteAccountView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user = request.user
        # Email user for confirmation
        # Implement soft delete or complete deletion with audit trail
        user.is_active = False
        user.save()
        return Response({"detail": "Account deleted successfully."})
```

---

### 1.3 Hardcoded Debug Credentials in .env

**File:** [.env](.env)

**Issue:** 
- `STRIPE_SECRET_KEY=sk_test_dummy` is a placeholder
- `STRIPE_WEBHOOK_SECRET=whsec_test_dummy` is a placeholder
- Debug email credentials exposed: `alishbannoor709@gmail.com`

**Impact:** Payment processing will fail in testing. Email delivery uses personal account. Security risk if .env is leaked.

**Fix:**
- Use actual Stripe test keys
- Use SendGrid/Brevo business email
- Add `.env` to `.gitignore` if not already done
- Use environment-specific configuration for prod

---

### 1.4 Missing Appointment History for Clients

**File:** [features/appointments/urls.py](features/appointments/urls.py)

**Issue:** No endpoint to view appointment history or completed appointments. Postman collection shows `GET /api/appointments/?status=SCHEDULED` but no history endpoint.

**Impact:** Clients cannot see their appointment history or past sessions.

**Fix:** Add to [features/appointments/urls.py](features/appointments/urls.py):
```python
path("history/", AppointmentHistoryView.as_view(), name="appointment-history"),
```

---

### 1.5 Missing Appointment Rating/Review Feature

**File:** [features/appointments/models.py](features/appointments/models.py) - no rating field

**Issue:** 
- Reviews model exists ([features/reviews/models.py](features/reviews/models.py)) but it's generic
- No way to rate appointments after completion
- No connection between appointments and reviews

**Impact:** Cannot collect feedback on therapist quality or session effectiveness.

**Fix:** Add rating model:
```python
class AppointmentRating(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='rating')
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    therapist = models.ForeignKey(TherapistProfile, on_delete=models.CASCADE)
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
```

---

### 1.6 Therapist Cannot Cancel Appointments with Reason

**File:** [features/appointments/urls.py](features/appointments/urls.py)

**Issue:** Only clients can cancel appointments via the `CancelAppointmentView`. No endpoint for therapists to cancel with reason.

**Impact:** Therapists cannot cancel emergencies or inform clients of cancellation reasons.

**Fix:** Extend cancel logic to handle both roles with reason tracking.

---

## 2. HIGH PRIORITY ISSUES

### 2.1 N+1 Query Problems - No Query Optimization

**Affected Files:** All views using related models

**Issue:** No `select_related()` or `prefetch_related()` usage found across all views. Examples:

- [features/appointments/views.py](features/appointments/views.py) - queries appointment with client, therapist, slot
- [features/therapist_patients/views.py](features/therapist_patients/views.py) - lists clients with related data
- [features/mood_trackers/views.py](features/mood_trackers/views.py) - emotion records with client

**Impact:** Each related object query triggers a database query. Listing 100 mood records = 100+ queries.

**Fix - Example for AppointmentDetailView:**
```python
# In features/appointments/views.py
class AppointmentDetailView(APIView):
    def get(self, request, appointment_id):
        appointment = Appointment.objects.select_related(
            'client__user', 
            'therapist__user', 
            'slot',
            'intake_form'
        ).get(id=appointment_id)
        # ...
```

Apply to all views that access related models.

---

### 2.2 Missing Environment Variable Defaults

**File:** [config/settings.py](config/settings.py) at line 160

**Issue:**
```python
REDIS_URL = env('REDIS_URL', default='redis://127.0.0.1:6379/1')  # Good
BREVO_API_KEY = env('BREVO_API_KEY')  # Bad - will crash if missing
```

**Impact:** App crashes on startup if `BREVO_API_KEY` is missing from .env.

**Fix:**
```python
BREVO_API_KEY = env('BREVO_API_KEY', default='test-key-for-dev')
```

---

### 2.3 Missing Email Service Configuration Validation

**File:** No email service initialization check

**Issue:** Email service is used but never validated. If Brevo credentials are wrong, emails fail silently.

**Fix:** Add startup check:
```python
# In config/settings.py or a signal
from django.core.checks import Warning, register

@register()
def check_email_service(app_configs, **kwargs):
    if not settings.BREVO_API_KEY or settings.BREVO_API_KEY == 'test-key-for-dev':
        return [Warning("Email service not properly configured")]
    return []
```

---

### 2.4 Inconsistent Error Handling Pattern

**Files:** Multiple views

**Issue:** Inconsistent exception handling:
- [features/admin_portal/views.py](features/admin_portal/views.py) lines 59-74: Uses try/except with generic Exception
- [features/mood_boosters/views.py](features/mood_boosters/views.py): Raises ClientOnlyException
- Some views use `raise_exception=True` on serializers, others don't

**Impact:** Unpredictable error responses to clients. Some exceptions are caught and hidden.

**Fix:** Standardize:
```python
# Always use specific exceptions
try:
    obj = Model.objects.get(id=id)
except Model.DoesNotExist:
    raise NotFound("Resource not found")
except Exception as e:
    logger.exception("Unexpected error")
    raise APIException("An unexpected error occurred")
```

---

### 2.5 Missing Therapist Approval Flow Endpoint Documentation

**File:** [features/admin_portal/urls.py](features/admin_portal/urls.py)

**Issue:** The approve endpoint exists but is inconsistent with Postman:
- Code: `POST /api/admin/therapists/{id}/approve/`
- Postman shows: `POST /api/admin/therapists/{{therapist_id}}/approve/`
- No endpoint for rejection/disapproval

**Impact:** Therapists cannot be rejected, only approved or remain in limbo.

**Fix:** Add rejection endpoint:
```python
@action(detail=True, methods=['post'])
def reject(self, request, pk=None):
    therapist = self.get_object()
    reason = request.data.get('reason', '')
    service = AdminPortalService()
    updated = service.reject_therapist(therapist.id, reason)
    return Response({"detail": "Therapist rejected"}, status=200)
```

---

### 2.6 Missing Notification Preferences Endpoint

**File:** [features/notifications/urls.py](features/notifications/urls.py)

**Issue:** Users have no way to set notification preferences. Notifications are sent but user preferences aren't configurable.

**Impact:** Users cannot opt-out of specific notification types.

**Fix:** Add notification preferences:
```python
# Model
class NotificationPreference(models.Model):
    user = ForeignKey(User, ...)
    email_on_appointment = BooleanField(default=True)
    email_on_messages = BooleanField(default=True)
    # ...

# Endpoint
path("preferences/", NotificationPreferencesView.as_view(), name="notification-preferences"),
```

---

### 2.7 Missing OTP Expiry in .env

**File:** [config/settings.py](config/settings.py) and [features/users/services.py](features/users/services.py)

**Issue:** OTP expiry is hardcoded to 15 minutes:
```python
# Line 31 in features/users/services.py
expires_at = timezone.now() + timedelta(minutes=15)
```

**Impact:** Cannot adjust OTP timeout without code change.

**Fix:**
```python
# In .env
OTP_EXPIRY_MINUTES=15

# In settings.py
OTP_EXPIRY_MINUTES = env('OTP_EXPIRY_MINUTES', default=15, cast=int)

# In services.py
expires_at = timezone.now() + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)
```

---

## 3. MEDIUM PRIORITY ISSUES

### 3.1 Missing Pagination Configuration in Multiple Views

**Files:**
- [features/admin_portal/views.py](features/admin_portal/views.py) - `TherapistApprovalViewSet` lists all pending therapists without pagination
- [features/support_center/urls.py](features/support_center/urls.py) - FAQ and Feedback viewsets no pagination config

**Issue:** No pagination settings on ViewSets.

**Impact:** Endpoints can return hundreds of records, causing slow responses.

**Fix:**
```python
from rest_framework.pagination import PageNumberPagination

class StandardPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'

# In ViewSet
class TherapistApprovalViewSet(ModelViewSet):
    pagination_class = StandardPagination
```

---

### 3.2 Missing Filtering on List Endpoints

**Files:**
- [features/admin_portal/views.py](features/admin_portal/views.py) - Can't filter therapists by status
- [features/support_center/urls.py](features/support_center/urls.py) - Can't filter FAQs by category
- [features/therapist_patients/views.py](features/therapist_patients/views.py) - Only basic search, no filtering

**Issue:** No filtering backends configured.

**Impact:** Clients must retrieve all data and filter client-side.

**Fix:**
```python
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter

class TherapistApprovalViewSet(ModelViewSet):
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['status', 'subscription_type']
    search_fields = ['user__email', 'user__name']
```

---

### 3.3 Circular Import Risk

**File:** [features/therapists/models.py](features/therapists/models.py) line 58

**Issue:**
```python
def clean(self):
    from features.users.models import User  # Importing inside method
    if self.user.role != User.Role.THERAPIST:
```

**Impact:** Could cause circular import issues during app initialization.

**Fix:** Move to top of file (features.users is already imported implicitly via AUTH_USER_MODEL).

---

### 3.4 Inconsistent Therapist CASCADE Settings

**File:** [features/appointments/models.py](features/appointments/models.py) line 22

**Issue:**
```python
therapist = models.ForeignKey(TherapistProfile, on_delete=models.CASCADE)
```

**Problem:** If a therapist is deleted, all their appointments cascade delete. If therapist suspends account, their history disappears.

**Impact:** Loss of appointment history when therapist account is deleted.

**Fix:**
```python
therapist = models.ForeignKey(TherapistProfile, on_delete=models.PROTECT, related_name='appointments')
# Or use SET_NULL for soft deletes
```

---

### 3.5 Missing Validation on User Registration Role

**File:** [features/users/serializers.py](features/users/serializers.py)

**Issue:** `UserCreateSerializer` accepts any role without validation:
```python
class UserCreateSerializer(serializers.ModelSerializer):
    # No role validation - user could set role to ADMIN
```

**Impact:** Users could self-assign ADMIN role during registration.

**Fix:**
```python
class UserCreateSerializer(serializers.ModelSerializer):
    def validate_role(self, value):
        if value not in [User.Role.CLIENT, User.Role.THERAPIST]:
            raise serializers.ValidationError("Invalid role")
        return value
```

---

### 3.6 Missing Password Strength Validation in Registration

**File:** [features/users/serializers.py](features/users/serializers.py)

**Issue:** No custom password validation beyond Django defaults.

**Impact:** Users could register with weak passwords (e.g., "password").

**Fix:**
```python
def validate_password(self, value):
    if len(value) < 8:
        raise ValidationError("Password must be at least 8 characters")
    if not any(char.isdigit() for char in value):
        raise ValidationError("Password must contain a digit")
    if not any(char.isupper() for char in value):
        raise ValidationError("Password must contain uppercase letter")
    return value
```

---

### 3.7 No Sorting Configuration on Therapist Slots

**File:** [features/slots/models.py](features/slots/models.py)

**Issue:** Slots are ordered by `start_time` but API views don't configure sorting options.

**Impact:** Cannot sort therapist availability by duration, price, etc.

**Fix:** Add sorting filters to slot listing views.

---

## 4. LOW PRIORITY ISSUES

### 4.1 Inconsistent URL Naming Conventions

**Files:** Multiple urls.py files

**Issue:**
- Some trailing slashes: `path("otp/send/", ...)`
- Some without: `path("month", ...)`  [features/therapist_calendar/urls.py](features/therapist_calendar/urls.py)

**Impact:** Inconsistent API, potential routing issues.

**Fix:** Enforce trailing slashes consistently:
```python
path("month/", CalendarMonthlyView.as_view(), name="..."),  # Add trailing slash
```

---

### 4.2 Missing Documentation on Complex Serializers

**Files:** Multiple serializers

**Issue:** No docstrings on complex serializers like `AppointmentListSerializer`, `TherapistProfileReadSerializer`.

**Impact:** Developers unclear on serializer purpose and field meanings.

**Fix:** Add docstrings:
```python
class AppointmentListSerializer(serializers.ModelSerializer):
    """
    Minimal appointment info for list views.
    Returns: id, status, scheduled_start, therapist name
    """
```

---

### 4.3 No Logging for Important Business Events

**Files:** [features/appointments/services.py](features/appointments/services.py), [features/payments/views.py](features/payments/views.py)

**Issue:** No logging for:
- Appointment reservation failures
- Payment failures
- Therapist rejections
- Stripe webhook errors (partial logging at line 24)

**Impact:** Difficult to debug production issues.

**Fix:** Add logging throughout services:
```python
logger.info(f"Appointment {appointment.id} reserved by {user.email}")
logger.error(f"Payment failed for appointment {appointment_id}: {str(e)}")
```

---

### 4.4 Missing Rate Limiting

**File:** [config/settings.py](config/settings.py)

**Issue:** No rate limiting configured. Users could spam endpoints.

**Impact:** API vulnerable to abuse.

**Fix:**
```python
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour'
    }
}
```

---

### 4.5 No CORS Configuration

**File:** [config/settings.py](config/settings.py)

**Issue:** No CORS headers configured for frontend integration.

**Impact:** Frontend at different domain cannot call API.

**Fix:**
```python
INSTALLED_APPS = [
    'corsheaders',  # Add this
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # Add before CommonMiddleware
    'django.middleware.common.CommonMiddleware',
]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "https://www.sootheu.com",
]
```

---

### 4.6 Missing Celery Task Error Handling

**File:** [features/appointments/tasks.py](features/appointments/tasks.py)

**Issue:** 
```python
@shared_task
def expire_unpaid_appointments():
    # No try/except for database errors
    # No retry configuration
```

**Impact:** Task failures won't retry, appointments may not expire.

**Fix:**
```python
@shared_task(bind=True, max_retries=3)
def expire_unpaid_appointments(self):
    try:
        # ... existing code
    except Exception as exc:
        self.retry(exc=exc, countdown=60)
```

---

### 4.7 Typo in URL Pattern

**File:** [features/therapist_calendar/urls.py](features/therapist_calendar/urls.py)

**Issue:**
```python
path("month", CalendarMonthlyView.as_view(), ...)  # Missing trailing slash
```

**Impact:** URL routing inconsistency.

**Fix:**
```python
path("month/", CalendarMonthlyView.as_view(), ...)
```

---

## 5. CODE DUPLICATION & REDUNDANCY ISSUES

### 5.1 Repeated Permission Checking

**Affected Views:**
- [features/therapist_dashboard/views.py](features/therapist_dashboard/views.py) - All 4 views check `IsTherapistAccountHolder`
- [features/therapist_patients/views.py](features/therapist_patients/views.py) - Repeated therapist checks
- [features/therapist_messages/views.py](features/therapist_messages/views.py) - Repeated checks

**Issue:** Same permission checks repeated across all therapist-related views.

**Fix:** Create mixin:
```python
class TherapistOnlyMixin:
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]
    
    def get_therapist(self):
        return self.request.user.therapist_profile

class VisitsTodayView(TherapistOnlyMixin, APIView):
    def get(self, request):
        therapist = self.get_therapist()
```

---

### 5.2 Duplicate Validation Patterns

**Files:**
- [features/users/services.py](features/users/services.py) - OTP validation
- [features/users/serializers.py](features/users/serializers.py) - Email validation

**Issue:** Email uniqueness checked in both places.

**Fix:** Keep validation in one place (serializer preferred).

---

### 5.3 Repeated Query Patterns

Multiple views reuse:
```python
user.role != User.Role.CLIENT
user.role == User.Role.THERAPIST
```

**Fix:** Add helper methods:
```python
# In User model
def is_client(self):
    return self.role == self.Role.CLIENT

def is_therapist(self):
    return self.role == self.Role.THERAPIST
```

---

## 6. SECURITY CONCERNS

### 6.1 Missing Helmet/Security Headers

**Issue:** No security headers configured (X-Frame-Options, X-Content-Type-Options, etc.)

**Fix:** Add to middleware:
```python
SECURE_CONTENT_SECURITY_POLICY = {
    'default-src': ("'self'",),
    'script-src': ("'self'", "'unsafe-inline'"),
}
```

---

### 6.2 DEBUG Mode in Development

**File:** [.env](.env)

**Issue:**
```
DEBUG=True
```

**Impact:** Stack traces exposed to users. Security settings disabled.

**Fix:** Use environment variable:
```python
DEBUG = env('DEBUG', default=False, cast=bool)
```

---

### 6.3 No Input Sanitization

**Issue:** JSONField and TextField inputs not sanitized.

**Impact:** Potential XSS attacks if data is displayed without escaping.

**Fix:** Use Django template escaping or DRF serializer validation.

---

### 6.4 OTP Attempt Limiting

**File:** [features/users/services.py](features/users/services.py)

**Issue:**
```python
if otp.attempts >= 5:
    raise ValidationError("Too many invalid OTP attempts.")
```

**Good:** Prevents brute force. But no rate limiting at endpoint level.

**Fix:** Add endpoint-level rate limiting (see section 4.4).

---

### 6.5 Missing JWT Token Blacklist

**File:** [config/settings.py](config/settings.py)

**Issue:**
```python
"ROTATE_REFRESH_TOKENS": False,
"BLACKLIST_AFTER_ROTATION": False,
```

**Impact:** Revoked tokens still valid until expiry.

**Fix:**
```python
"ROTATE_REFRESH_TOKENS": True,
"BLACKLIST_AFTER_ROTATION": True,
```

And add TokenBlacklist app.

---

## 7. DATABASE & RELATIONSHIP ISSUES

### 7.1 Risky CASCADE Delete Settings

**Table:**

| Model | ForeignKey | on_delete | Risk |
|-------|-----------|-----------|------|
| Appointment | Client | CASCADE | Deleting user deletes all appointments |
| Appointment | TherapistProfile | CASCADE | Deleting therapist loses appointment history |
| Payment | Appointment | CASCADE | Medium - OK |
| Slot | TherapistProfile | CASCADE | Medium - slots are ephemeral |

**Fix:** Use PROTECT or SET_NULL for critical data:
```python
client = models.ForeignKey(Client, on_delete=models.PROTECT)
therapist = models.ForeignKey(TherapistProfile, on_delete=models.SET_NULL, null=True)
```

---

### 7.2 Missing Indexes for Common Queries

**Recommended Indexes:**

```python
# In appointments/models.py
class Meta:
    indexes = [
        models.Index(fields=["expires_at"]),
        models.Index(fields=["status"]),
        models.Index(fields=["client", "status"]),  # Missing
        models.Index(fields=["therapist", "status"]),  # Missing
    ]

# In notifications/models.py - already has good indexes
# In mood_trackers/models.py - already has good indexes

# In therapist_messages/models.py
class Meta:
    indexes = [
        models.Index(fields=["therapist", "last_message_at"]),  # Missing
    ]
```

---

### 7.3 Missing Constraints

**Potential Constraints:**

```python
# In appointments/models.py
class Meta:
    constraints = [
        models.CheckConstraint(
            check=models.Q(scheduled_end__gt=models.F('scheduled_start')),
            name='end_after_start'
        ),
    ]
```

---

## 8. MISSING INTUITIVE FEATURES (User Experience)

### 8.1 No Search Functionality

**Missing:**
- Search therapists by name, speciality
- Search past appointments
- Search mood history

**Fix:** Add search to therapist list and appointment queries.

---

### 8.2 No Sorting Options

**Missing:**
- Sort therapists by rating, price, availability
- Sort appointments by date, status
- Sort mood records by intensity

**Fix:** Configure `ordering` and search filters.

---

### 8.3 No Bulk Operations

**Missing:**
- Delete multiple notifications
- Archive multiple appointments
- Bulk export mood data

**Impact:** Reduces efficiency for power users.

---

### 8.4 No Data Export

**Missing:**
- Export mood data as CSV
- Export appointment history as PDF
- Export therapist availability

**Fix:** Add export endpoints.

---

## 9. CONFIGURATION & SETUP ISSUES

### 9.1 Missing Settings for Production

**File:** [config/settings.py](config/settings.py)

**Missing Settings:**
```python
# Not configured
ALLOWED_HOSTS = []  # Should be ['sootheu.com']
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
```

**Fix:**
```python
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['localhost', '127.0.0.1'])
SECURE_SSL_REDIRECT = env('SECURE_SSL_REDIRECT', default=True)
SESSION_COOKIE_SECURE = env('SESSION_COOKIE_SECURE', default=True)
```

---

### 9.2 Missing Logging Configuration

**Issue:** No logging configuration for production errors.

**Fix:**
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': 'error.log',
        },
    },
    'root': {
        'handlers': ['file'],
        'level': 'INFO',
    },
}
```

---

### 9.3 Missing Database Connection Pooling

**Issue:** Django default allocates new connection per request.

**Fix:** Add connection pooling:
```python
DATABASES = {
    'default': {
        **env.db('DATABASE_URL'),
        'CONN_MAX_AGE': 600,
        'OPTIONS': {
            'connect_timeout': 10,
        }
    }
}
```

---

### 9.4 Missing Static Files Configuration

**Issue:** `STATIC_URL = 'static/'` but no `STATIC_ROOT` for production.

**Fix:**
```python
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
```

---

## 10. ENDPOINT ANALYSIS

### 10.1 Endpoints Defined in Code

**Total Endpoints:** ~50+ across all apps

**Summary by Category:**
- Authentication: 8 endpoints (Register, Login, OTP, Consent)
- Admin Portal: 5 endpoints (Dashboard, Therapist approval, Feedback)
- Appointments: 7 endpoints (Reserve, intake, list, detail, reschedule, cancel)
- Therapist Dashboard: 4 endpoints (Visits, Stats, Revenue, Appointments)
- Therapist Profile: 1 endpoint (Me)
- Therapist Calendar: 2 endpoints (Monthly, Daily)
- Therapist Messages: 4 endpoints (Conversations, History, Send, Undo)
- Therapist Patients: 2 endpoints (List, Detail)
- Mood Tracking: 4 endpoints (Add, Counts, Chart, Notes)
- Mood Boosters: 6 endpoints (List, Random, Categories, Save, Saved, Unsave)
- Coping Mechanisms: 1 endpoint (List)
- Notifications: 4 endpoints (List, Mark read, Delete, Delete all)
- Payments: 2 endpoints (Create intent, Webhook)
- Payment Methods: 3 endpoints (List, Add, Remove)
- Support Center: 4 endpoints (FAQ list/detail, Feedback list/create)
- Reviews: 4 endpoints (List, Create, Update, Destroy)
- Intake Forms: 1 endpoint (Onboarding)
- Appointment Sessions: 2 endpoints (Join, End)
- Therapist Reports: 1 endpoint (Reports)

---

### 10.2 Postman vs Code Endpoint Mismatch

**Endpoints in Postman but Code Not Clear:**
1. ✓ All authentication endpoints present
2. ✓ All admin portal endpoints present
3. ✓ All appointment endpoints present
4. ? User dashboard endpoint exists but incomplete

**Endpoints in Code but Not in Postman:**
1. Therapist Reports endpoint
2. Individual Therapist profile GET
3. Appointment sessions (Join/End)

---

## 11. PRIORITIZED ACTION PLAN

### Phase 1: Critical (Do First - 1 week)

- [ ] Add user profile update endpoint ([features/users/urls.py](features/users/urls.py))
- [ ] Add account deletion feature
- [ ] Fix Stripe credentials in .env
- [ ] Add N+1 query optimization (select_related/prefetch_related)
- [ ] Add validation for user role during registration
- [ ] Add missing BREVO_API_KEY default in settings

### Phase 2: High (1-2 weeks)

- [ ] Add appointment rating/review feature
- [ ] Add therapist cancel appointment endpoint
- [ ] Add appointment history endpoint
- [ ] Standardize error handling patterns
- [ ] Add pagination to all list views
- [ ] Add filtering/sorting to list endpoints

### Phase 3: Medium (2-4 weeks)

- [ ] Add notification preferences endpoint
- [ ] Fix CASCADE delete settings in models
- [ ] Add Celery task retry logic
- [ ] Add logging throughout services
- [ ] Add rate limiting
- [ ] Add CORS configuration

### Phase 4: Low (Polish - 4+ weeks)

- [ ] Fix URL naming consistency
- [ ] Add docstrings to serializers
- [ ] Add security headers
- [ ] Add production settings configuration
- [ ] Add database connection pooling
- [ ] Add data export features

---

## 12. SUMMARY TABLE

| Issue | Severity | Category | File | Line | Effort |
|-------|----------|----------|------|------|--------|
| No profile update | CRITICAL | Feature | users/urls.py | N/A | 1 hr |
| No account deletion | CRITICAL | Feature | users/views.py | N/A | 2 hrs |
| Hardcoded Stripe keys | CRITICAL | Security | .env | All | 30 min |
| Missing appointment history | CRITICAL | Feature | appointments/urls.py | N/A | 1 hr |
| No appointment rating | CRITICAL | Feature | reviews/models.py | N/A | 3 hrs |
| N+1 queries | HIGH | Performance | All views | Multiple | 4 hrs |
| No pagination | HIGH | UX | admin_portal/views.py | Multiple | 2 hrs |
| No filtering | HIGH | UX | Multiple | Multiple | 2 hrs |
| Inconsistent error handling | HIGH | Quality | Multiple | Multiple | 3 hrs |
| Missing CASCADE fixes | MEDIUM | Data | appointments/models.py | 20-22 | 1 hr |
| No rate limiting | MEDIUM | Security | config/settings.py | N/A | 1 hr |
| No CORS | MEDIUM | Setup | config/settings.py | N/A | 30 min |

---

## Conclusion

The SootheU application has a **solid architectural foundation** but requires attention in several areas:

1. **Immediate Focus:** Critical missing features (profile update, account deletion, appointment history)
2. **Quick Wins:** Query optimization and pagination will significantly improve performance
3. **User Experience:** Add filtering, sorting, and data export features
4. **Security:** Fix credentials, add rate limiting, and security headers
5. **Operations:** Add logging, error handling standardization, and production configuration

**Estimated Total Remediation Time:** 40-50 hours of development
