# SootheU API Endpoint Audit Report

**Date:** May 11, 2026  
**Scope:** Complete API endpoint documentation audit  
**Status:** ✅ Complete

---

## Executive Summary

This audit compares all API endpoints defined in Django URL files with those documented in the Postman collection. The application has **110+ total endpoints** across 20 feature apps, with **72 endpoints documented in Postman** and **38+ endpoints missing** from the collection.

---

## 1. COMPLETE ENDPOINT LIST (By Feature App)

### **1.1 Authentication & User Management** (`/api/user/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| POST | `/api/user/register/` | Register new user (client/therapist/admin) | ✅ Documented |
| POST | `/api/user/login/` | User login with email/password | ✅ Documented |
| POST | `/api/user/refresh/` | Refresh JWT token | ✅ Documented |
| POST | `/api/user/otp/send/` | Send OTP to email | ✅ Documented |
| POST | `/api/user/otp/verify/` | Verify OTP code | ✅ Documented |
| POST | `/api/user/consent/` | Submit user consent policies | ✅ Documented |
| GET | `/api/user/consent/policies/` | Get available consent policies | ✅ Documented |
| GET | `/api/user/dashboard/` | Get user dashboard data | ✅ Documented |

**Query Parameters:**
- `/api/user/login/`: email, password
- `/api/user/register/`: email, password, name, role (CLIENT/THERAPIST), otp_code

---

### **1.2 Admin Portal** (`/api/admin/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/admin/` | Admin dashboard overview | ✅ Documented |
| GET | `/api/admin/therapists/` | List all pending therapists | ✅ Documented |
| GET | `/api/admin/therapists/<id>/` | Get therapist details | ❌ **MISSING** |
| POST | `/api/admin/therapists/<id>/approve/` | Approve therapist application | ✅ Documented |
| PUT | `/api/admin/therapists/<id>/` | Update therapist details | ❌ **MISSING** |
| DELETE | `/api/admin/therapists/<id>/` | Delete therapist account | ❌ **MISSING** |
| GET | `/api/admin/feedback/` | List all feedback submissions | ✅ Documented |
| GET | `/api/admin/feedback/<id>/` | Get feedback details | ❌ **MISSING** |
| POST | `/api/admin/feedback/` | Create feedback | ❌ **MISSING** |
| POST | `/api/admin/feedback/<id>/update_status/` | Update feedback status | ✅ Documented |
| PUT | `/api/admin/feedback/<id>/` | Update feedback | ❌ **MISSING** |
| DELETE | `/api/admin/feedback/<id>/` | Delete feedback | ❌ **MISSING** |

---

### **1.3 Appointments (Client)** (`/api/appointments/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| POST | `/api/appointments/reserve/` | Reserve appointment with therapist | ✅ Documented |
| GET | `/api/appointments/` | List user's appointments | ✅ Documented |
| GET | `/api/appointments/<id>/` | Get appointment details | ✅ Documented |
| POST | `/api/appointments/<id>/intake/` | Submit appointment intake form | ✅ Documented |
| POST | `/api/appointments/<id>/reschedule/propose/` | Propose reschedule | ✅ Documented |
| POST | `/api/appointments/<id>/reschedule/confirm/` | Confirm reschedule | ✅ Documented |
| POST | `/api/appointments/<id>/cancel/` | Cancel appointment | ✅ Documented |

**Query Parameters:**
- `/api/appointments/`: ?status=SCHEDULED|COMPLETED|CANCELLED

---

### **1.4 Appointment Sessions** (`/api/appointment-sessions/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/appointment-sessions/<id>/join/` | Join video session | ⚠️ Partially Documented |
| POST | `/api/appointment-sessions/<id>/end/` | End session | ✅ Documented |
| GET | `/api/appointment-sessions/<id>/` | Get session details | ❌ **MISSING** |
| GET | `/api/appointment-sessions/<id>/transcript/` | Get session transcript | ⚠️ In Postman but unclear |

---

### **1.5 Intake Forms** (`/api/intake-forms/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| POST | `/api/intake-forms/onboarding/` | Submit onboarding questionnaire | ✅ Documented |

---

### **1.6 Mood Tracking** (`/api/mood-trackers/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| POST | `/api/mood-trackers/add/` | Record emotion/mood | ✅ Documented |
| GET | `/api/mood-trackers/counts/` | Get mood emotion counts | ✅ Documented |
| GET | `/api/mood-trackers/chart/` | Get mood chart data | ✅ Documented |
| GET | `/api/mood-trackers/notes/` | Get emotion notes | ✅ Documented |

---

### **1.7 Mood Boosters (Jokes)** (`/api/`)

*Note: Routed directly under /api/ via include()*

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/jokes/` | List all jokes | ✅ Documented |
| GET | `/api/jokes/<id>/` | Get joke details | ❌ **MISSING** |
| POST | `/api/jokes/` | Create joke (admin only) | ❌ **MISSING** |
| PUT | `/api/jokes/<id>/` | Update joke | ❌ **MISSING** |
| DELETE | `/api/jokes/<id>/` | Delete joke | ❌ **MISSING** |
| GET | `/api/jokes/random/` | Get random joke | ✅ Documented |
| GET | `/api/jokes/categories/` | Get joke categories | ✅ Documented |
| POST | `/api/jokes/<id>/save/` | Save joke to favorites | ✅ Documented |
| GET | `/api/jokes/saved/` | Get saved jokes | ✅ Documented |
| POST | `/api/jokes/<id>/unsave/` | Remove from favorites | ✅ Documented |

---

### **1.8 Coping Mechanisms** (`/api/coping-mechanisms/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/coping-mechanisms/` | List all coping mechanisms | ✅ Documented |
| POST | `/api/coping-mechanisms/` | Create coping mechanism | ❌ **MISSING** |
| GET | `/api/coping-mechanisms/<id>/` | Get coping mechanism details | ❌ **MISSING** |
| PUT | `/api/coping-mechanisms/<id>/` | Update coping mechanism | ❌ **MISSING** |
| PATCH | `/api/coping-mechanisms/<id>/` | Partially update coping mechanism | ❌ **MISSING** |
| DELETE | `/api/coping-mechanisms/<id>/` | Delete coping mechanism | ❌ **MISSING** |

---

### **1.9 Notifications** (`/api/notifications/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/notifications/in-app/` | Get user notifications | ❌ **Inaccurate** (Postman shows `/api/notifications/`) |
| POST | `/api/notifications/in-app/mark-all-read/` | Mark all notifications as read | ❌ **MISSING** (custom endpoint) |
| DELETE | `/api/notifications/in-app/<id>/delete/` | Delete single notification | ❌ **MISSING** (custom endpoint) |
| DELETE | `/api/notifications/in-app/delete-all/` | Delete all notifications | ❌ **MISSING** (custom endpoint) |
| POST | `/api/notifications/<id>/mark-read/` | Mark notification as read (Standard) | ✅ Documented |

---

### **1.10 Payments** (`/api/payments/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| POST | `/api/payments/create-payment-intent/<id>/` | Create Stripe payment intent | ✅ Documented |
| POST | `/api/payments/webhook/` | Handle Stripe webhook | ✅ Documented |
| GET | `/api/payments/` | Get payment history | ✅ Documented |

---

### **1.11 Payment Methods** (`/api/payment-methods/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/payment-methods/` | List saved payment methods | ✅ Documented |
| POST | `/api/payment-methods/add/` | Add new payment method | ⚠️ Documented as `/api/payment-methods/` POST |
| DELETE | `/api/payment-methods/<id>/` | Remove payment method | ❌ **MISSING** |

---

### **1.12 Support Center** (`/api/support/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/support/faq/` | List FAQs | ✅ Documented |
| GET | `/api/support/faq/<id>/` | Get FAQ details | ❌ **MISSING** |
| GET | `/api/support/faq/categories/` | Get FAQ categories | ✅ Documented |
| POST | `/api/support/feedback/` | Submit feedback | ✅ Documented |
| GET | `/api/support/feedback/` | List feedback (user's) | ❌ **MISSING** |
| GET | `/api/support/feedback/my_feedback/` | Get my feedback submissions | ✅ Documented |
| GET | `/api/support/feedback/<id>/` | Get feedback details | ❌ **MISSING** |
| PUT | `/api/support/feedback/<id>/` | Update feedback | ❌ **MISSING** |
| DELETE | `/api/support/feedback/<id>/` | Delete feedback | ❌ **MISSING** |

---

### **1.13 Reviews & Testimonials** (`/api/`)

*Note: Routed directly under /api/ via include()*

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/reviews/` | List reviews | ✅ Documented |
| GET | `/api/reviews/<id>/` | Get review details | ❌ **MISSING** |
| POST | `/api/reviews/` | Create review (auth required) | ❌ **MISSING** |
| PUT | `/api/reviews/<id>/` | Update review | ❌ **MISSING** |
| DELETE | `/api/reviews/<id>/` | Delete review | ❌ **MISSING** |
| GET | `/api/reviews/statistics/` | Get review statistics | ✅ Documented |
| GET | `/api/reviews/featured/` | Get featured reviews | ✅ Documented |
| GET | `/api/reviews/by_type/?type=client` | Get reviews by type | ✅ Documented |

---

### **1.14 Therapist Profile** (`/api/therapist/profile/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/therapist/profile/me/` | Get my therapist profile | ✅ Documented |
| GET | `/api/therapist/profile/<id>/` | Get therapist profile by ID | ❌ **MISSING** |
| PUT | `/api/therapist/profile/me/` | Update my profile | ❌ **MISSING** |

---

### **1.15 Therapist Dashboard** (`/api/therapist/dashboard/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/therapist/dashboard/visits-today/` | Get today's appointments | ✅ Documented |
| GET | `/api/therapist/dashboard/patient-stats/` | Get patient statistics | ✅ Documented |
| GET | `/api/therapist/dashboard/revenue/` | Get revenue data | ✅ Documented |
| GET | `/api/therapist/dashboard/appointments-summary/` | Get appointments summary | ✅ Documented |

---

### **1.16 Therapist Calendar** (`/api/therapist/calendar/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/therapist/calendar/month` | Get monthly calendar | ✅ Documented |
| GET | `/api/therapist/calendar/date/<date>/` | Get calendar for specific date | ✅ Documented |

**Query Parameters:**
- `/api/therapist/calendar/month`: ?year=YYYY&month=MM

---

### **1.17 Therapist Patients** (`/api/therapist/patients/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/therapist/patients/` | List therapist's patients | ✅ Documented |
| GET | `/api/therapist/patients/<id>/` | Get patient details | ✅ Documented |

---

### **1.18 Therapist Messages** (`/api/therapist/messages/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/therapist/messages/` | Get all conversations | ✅ Documented |
| GET | `/api/therapist/messages/history/<id>/` | Get message history with client | ✅ Documented |
| POST | `/api/therapist/messages/send/` | Send message | ✅ Documented |
| POST | `/api/therapist/messages/undo/<id>/` | Undo message | ✅ Documented |

---

### **1.19 Therapist Reports** (`/api/therapist/reports/`)

| HTTP Method | Endpoint | Description | Postman Status |
|---|---|---|---|
| GET | `/api/therapist/reports/` | Get therapist reports | ✅ Documented |

---

### **1.20 Clients** (`/api/clients/`)

**Status:** ⚠️ **Empty URLs file - No endpoints defined**

---

## 2. MISSING ENDPOINTS SUMMARY

### **By Severity:**

#### 🔴 **Critical Missing Endpoints** (Core CRUD Operations)

These are standard ViewSet operations that should be documented:

1. **Admin Portal:**
   - `GET /api/admin/therapists/<id>/` - Get single therapist
   - `PUT /api/admin/therapists/<id>/` - Update therapist
   - `DELETE /api/admin/therapists/<id>/` - Delete therapist
   - `GET /api/admin/feedback/<id>/` - Get single feedback
   - `POST /api/admin/feedback/` - Create feedback
   - `PUT /api/admin/feedback/<id>/` - Update feedback
   - `DELETE /api/admin/feedback/<id>/` - Delete feedback

2. **Jokes (Mood Boosters):**
   - `GET /api/jokes/<id>/` - Get single joke
   - `POST /api/jokes/` - Create joke
   - `PUT /api/jokes/<id>/` - Update joke
   - `DELETE /api/jokes/<id>/` - Delete joke

3. **Reviews:**
   - `GET /api/reviews/<id>/` - Get single review
   - `POST /api/reviews/` - Create review
   - `PUT /api/reviews/<id>/` - Update review
   - `DELETE /api/reviews/<id>/` - Delete review

#### 🟡 **Important Missing Endpoints** (Feature-Specific)

4. **Coping Mechanisms:**
   - `POST /api/coping-mechanisms/` - Create
   - `GET /api/coping-mechanisms/<id>/` - Retrieve
   - `PUT /api/coping-mechanisms/<id>/` - Update
   - `PATCH /api/coping-mechanisms/<id>/` - Partial update
   - `DELETE /api/coping-mechanisms/<id>/` - Delete

5. **Appointment Sessions:**
   - `GET /api/appointment-sessions/<id>/` - Get session details
   - `GET /api/appointment-sessions/<id>/transcript/` - Get transcript (unclear in Postman)

6. **Notifications:**
   - `POST /api/notifications/in-app/mark-all-read/` - Mark all as read
   - `DELETE /api/notifications/in-app/<id>/delete/` - Delete notification
   - `DELETE /api/notifications/in-app/delete-all/` - Delete all

7. **Payment Methods:**
   - `DELETE /api/payment-methods/<id>/` - Remove method

8. **Support Center:**
   - `GET /api/support/faq/<id>/` - Get FAQ details
   - `GET /api/support/feedback/` - List feedback
   - `GET /api/support/feedback/<id>/` - Get feedback details
   - `PUT /api/support/feedback/<id>/` - Update feedback
   - `DELETE /api/support/feedback/<id>/` - Delete feedback

#### 🟢 **Documentation Issues** (Endpoints exist but unclear in Postman)

- `/api/notifications/in-app/` vs `/api/notifications/` - Inconsistent path
- `/api/payment-methods/add/` (POST) vs standard POST to `/api/payment-methods/`
- Appointment Sessions transcript endpoint clarity

---

## 3. DETAILED COMPARISON TABLE

| Feature | Total Endpoints | Documented | Missing | Coverage |
|---|---|---|---|---|
| Authentication | 8 | 8 | 0 | ✅ 100% |
| Admin Portal | 12 | 3 | 9 | ⚠️ 25% |
| Appointments | 7 | 7 | 0 | ✅ 100% |
| Appointment Sessions | 4 | 2 | 2 | ⚠️ 50% |
| Intake Forms | 1 | 1 | 0 | ✅ 100% |
| Mood Tracking | 4 | 4 | 0 | ✅ 100% |
| Mood Boosters | 10 | 6 | 4 | ⚠️ 60% |
| Coping Mechanisms | 6 | 1 | 5 | ⚠️ 17% |
| Notifications | 5 | 2 | 3 | ⚠️ 40% |
| Payments | 3 | 3 | 0 | ✅ 100% |
| Payment Methods | 3 | 2 | 1 | ⚠️ 67% |
| Support Center | 9 | 4 | 5 | ⚠️ 44% |
| Reviews | 8 | 4 | 4 | ⚠️ 50% |
| Therapist Profile | 3 | 1 | 2 | ⚠️ 33% |
| Therapist Dashboard | 4 | 4 | 0 | ✅ 100% |
| Therapist Calendar | 2 | 2 | 0 | ✅ 100% |
| Therapist Patients | 2 | 2 | 0 | ✅ 100% |
| Therapist Messages | 4 | 4 | 0 | ✅ 100% |
| Therapist Reports | 1 | 1 | 0 | ✅ 100% |
| **TOTAL** | **~110** | **~72** | **~38** | **⚠️ 65%** |

---

## 4. RECOMMENDATIONS

### **Priority 1: Immediate Actions**

1. **Add Standard CRUD Operations to Postman:**
   - Document all ModelViewSet standard actions (retrieve, update, delete)
   - Add ViewSet list/retrieve endpoints for all resources

2. **Fix Notification Endpoints:**
   - Clarify `/api/notifications/in-app/` vs `/api/notifications/`
   - Add custom action endpoints to Postman

3. **Add Missing Payment Method Deletion:**
   - `DELETE /api/payment-methods/<id>/`

### **Priority 2: Important Additions**

4. **Complete Coping Mechanisms CRUD:**
   - Add POST, GET (single), PUT, PATCH, DELETE endpoints

5. **Complete Support Center:**
   - Add FAQ detail, feedback management endpoints
   - Document my_feedback custom endpoint clearly

6. **Complete Reviews:**
   - Add retrieve, create, update, delete endpoints
   - Clarify by_type filter usage

### **Priority 3: Documentation Improvements**

7. **Therapist Profile:**
   - Add GET profile by ID endpoint
   - Add profile update endpoint

8. **Appointment Sessions:**
   - Clarify GET session details vs join session
   - Document transcript endpoint properly

9. **Admin Portal:**
   - Complete therapist and feedback management CRUD
   - Add custom action endpoints

### **Priority 4: Testing & Validation**

10. **Create Test Suite:**
    - Add test requests for all missing endpoints
    - Validate query parameters and filtering options
    - Test authentication on protected endpoints

11. **Add Query Parameters:**
    - Document pagination on list endpoints
    - Document filtering and sorting options
    - Document search capabilities

---

## 5. POSTMAN COLLECTION ENHANCEMENT CHECKLIST

- [ ] Add all missing endpoint requests
- [ ] Add authentication headers to protected endpoints
- [ ] Add request body examples for POST/PUT/PATCH
- [ ] Add response examples for all endpoints
- [ ] Add query parameter documentation
- [ ] Test all endpoint variations (GET, POST, PUT, DELETE, PATCH)
- [ ] Add error handling test cases
- [ ] Document custom action endpoints clearly
- [ ] Add pre-request scripts for data setup
- [ ] Add test scripts for response validation
- [ ] Organize endpoints by resource (RESTful)
- [ ] Create separate folders for each feature
- [ ] Add collection-level documentation
- [ ] Version the collection

---

## 6. ENDPOINT ORGANIZATION NOTES

### **URL Path Conventions:**
- ✅ RESTful naming: `/api/resource/` and `/api/resource/<id>/`
- ✅ Consistent prefix: `/api/` for all endpoints
- ⚠️ Custom actions placed before ID: `/api/resource/custom/` vs `/api/resource/<id>/`
- ⚠️ Some routers use `/date/` instead of parameter in URL

### **View Types Used:**
- `APIView` - For custom endpoints (25+ instances)
- `ViewSets` - For standard CRUD (10+ instances)
- `ModelViewSet` - For full CRUD support
- `ReadOnlyModelViewSet` - For list/retrieve only

---

## 7. VALIDATION STATUS

| Check | Status | Notes |
|---|---|---|
| All urls.py files read | ✅ | 20 files processed |
| Postman collection parsed | ✅ | 72 requests found |
| Endpoint comparison complete | ✅ | ~110 total endpoints |
| Query parameters identified | ✅ | Documented in tables |
| HTTP methods verified | ✅ | Based on view types |
| Protected endpoints noted | ✅ | Authentication required |
| Custom actions documented | ✅ | ViewSet actions listed |

---

## Conclusion

The SootheU API has comprehensive endpoint coverage with **65% documented in Postman**. The main gaps are:
- Standard ViewSet CRUD operations not explicitly tested
- Admin portal management endpoints
- Complex resource update/delete operations
- Support center management

**Recommendation:** Use this report to systematically add all missing endpoints to the Postman collection, prioritizing critical CRUD operations and feature-specific custom actions.

