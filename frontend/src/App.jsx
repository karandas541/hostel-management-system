import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import ProtectedRoute from './components/routing/ProtectedRoute';
import AppLayout from './components/layout/AppLayout';
import Login from './pages/Login';
import Unauthorized from './pages/Unauthorized';
import NotFound from './pages/NotFound';
import PlaceholderView from './pages/PlaceholderView';
import OwnerDashboard from './pages/owner/OwnerDashboard';
import WardenDashboard from './pages/warden/WardenDashboard';
import StudentDashboard from './pages/student/StudentDashboard';
import ParentDashboard from './pages/parent/ParentDashboard';
import AccountantDashboard from './pages/accountant/AccountantDashboard';
import GuardDashboard from './pages/guard/GuardDashboard';
import MessDashboard from './pages/mess/MessDashboard';
import { ROLES } from './utils/constants';

function RootRedirect() {
  const { isAuthenticated, getDashboardRoute, loading } = useAuth();
  if (loading) return null;
  return <Navigate to={isAuthenticated ? getDashboardRoute() : '/login'} replace />;
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Public Authentication Route */}
          <Route path="/login" element={<Login />} />
          <Route path="/unauthorized" element={<Unauthorized />} />

          {/* Root Redirect */}
          <Route path="/" element={<RootRedirect />} />

          {/* =============================================================== */}
          {/* 1. OWNER / EXECUTIVE DIRECTOR (role: 'owner')                   */}
          {/* =============================================================== */}
          <Route
            path="/owner"
            element={
              <ProtectedRoute allowedRoles={[ROLES.OWNER]}>
                <AppLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<OwnerDashboard />} />
            <Route
              path="expenses"
              element={
                <PlaceholderView
                  title="Hostel Operational Expenses Ledger"
                  description="View, record, filter, and audit hostel expenditures across utilities, mess, salaries, and repairs."
                  stage="Stage 3"
                  endpoints={['GET /api/owner/expenses', 'POST /api/owner/expenses', 'DELETE /api/owner/expenses/{expense_id}']}
                />
              }
            />
            <Route
              path="staff"
              element={
                <PlaceholderView
                  title="Staff & Personnel Management"
                  description="Review active wardens and security guards, toggle active service statuses, and supervise staff."
                  stage="Stage 3"
                  endpoints={['GET /api/owner/wardens', 'POST /api/owner/wardens/{warden_id}/toggle-status', 'GET /api/owner/guards', 'POST /api/owner/guards/{guard_id}/toggle-status']}
                />
              }
            />
            <Route
              path="notices"
              element={
                <PlaceholderView
                  title="Broadcast Notices & Administrative Audit Log"
                  description="Issue campus announcements, review high-value event audit trails, and oversee maintenance tickets."
                  stage="Stage 3"
                  endpoints={['GET /api/owner/audit-logs', 'POST /api/owner/broadcast-notice', 'GET /api/owner/maintenance-tasks', 'POST /api/owner/maintenance-tasks', 'PATCH /api/owner/maintenance-tasks/{task_id}/status']}
                />
              }
            />
          </Route>

          {/* =============================================================== */}
          {/* 2. WARDEN / ADMINISTRATOR (role: 'admin')                       */}
          {/* =============================================================== */}
          <Route
            path="/warden"
            element={
              <ProtectedRoute allowedRoles={[ROLES.WARDEN]}>
                <AppLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<WardenDashboard />} />
            <Route
              path="rooms"
              element={
                <PlaceholderView
                  title="Room & Bed Allocation Management"
                  description="Room occupancy status, bed allocations, room type capacities, and resident bed checkouts."
                  stage="Stage 3"
                  endpoints={['GET /api/warden/rooms', 'POST /api/warden/rooms', 'GET /api/warden/allocations', 'POST /api/warden/allocate-room', 'POST /api/warden/deallocate-room']}
                />
              }
            />
            <Route
              path="students"
              element={
                <PlaceholderView
                  title="Student Resident Directory"
                  description="Register new student profiles, view room assignments, and provision student web credentials."
                  stage="Stage 3"
                  endpoints={['GET /api/warden/students', 'POST /api/warden/students', 'POST /api/auth/student-credentials']}
                />
              }
            />
            <Route
              path="attendance"
              element={
                <PlaceholderView
                  title="Student Attendance Register"
                  description="Mark daily student entry and exit attendance, inspect attendance logs, and monitor campus roll calls."
                  stage="Stage 3"
                  endpoints={['GET /api/warden/attendance/today', 'GET /api/warden/attendance/all', 'POST /api/warden/attendance/entry', 'POST /api/warden/attendance/exit']}
                />
              }
            />
            <Route
              path="complaints"
              element={
                <PlaceholderView
                  title="Student Complaints Review & Resolution"
                  description="Manage resident maintenance and hostel grievances, assign technicians, and resolve complaint tickets."
                  stage="Stage 3"
                  endpoints={['GET /api/warden/complaints', 'PATCH /api/warden/complaints/{complaint_id}/assign', 'PATCH /api/warden/complaints/{complaint_id}/resolve']}
                />
              }
            />
            <Route
              path="leaves"
              element={
                <PlaceholderView
                  title="Student Leave & Outpass Reviews"
                  description="Review pending student leaves, check parental approval status, and approve or reject applications."
                  stage="Stage 3"
                  endpoints={['GET /api/warden/leaves', 'PATCH /api/warden/leaves/{leave_id}/status']}
                />
              }
            />
          </Route>

          {/* =============================================================== */}
          {/* 3. STUDENT RESIDENT (role: 'student')                           */}
          {/* =============================================================== */}
          <Route
            path="/student"
            element={
              <ProtectedRoute allowedRoles={[ROLES.STUDENT]}>
                <AppLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<StudentDashboard />} />
            <Route
              path="profile"
              element={
                <PlaceholderView
                  title="Personal Profile & Academic Details"
                  description="View verified profile data, room bed assignment, and guardian contact records."
                  stage="Stage 4"
                  endpoints={['GET /api/student/profile']}
                />
              }
            />
            <Route
              path="fees"
              element={
                <PlaceholderView
                  title="Fee Statements & Payment History"
                  description="Review assigned invoices, payment status, remaining dues, and payment receipts."
                  stage="Stage 4"
                  endpoints={['GET /api/student/fees']}
                />
              }
            />
            <Route
              path="attendance"
              element={
                <PlaceholderView
                  title="Personal Attendance Telemetry"
                  description="Chronological campus entry/exit timestamps and overall monthly attendance percentage."
                  stage="Stage 4"
                  endpoints={['GET /api/student/attendance']}
                />
              }
            />
            <Route
              path="complaints"
              element={
                <PlaceholderView
                  title="Complaints & Maintenance Tickets"
                  description="Lodge maintenance requests, track assignment to staff, and monitor resolution status."
                  stage="Stage 4"
                  endpoints={['GET /api/student/complaints', 'POST /api/student/complaints']}
                />
              }
            />
            <Route
              path="leaves"
              element={
                <PlaceholderView
                  title="Leave & Outpass Applications"
                  description="Submit outpass and vacation leave requests, view approval status, and track parental consent."
                  stage="Stage 4"
                  endpoints={['GET /api/student/leaves', 'POST /api/student/leaves']}
                />
              }
            />
            <Route
              path="menu"
              element={
                <PlaceholderView
                  title="Weekly Dining & Mess Menu"
                  description="View 7-day meal schedules for Breakfast, Lunch, Evening Snacks, and Dinner."
                  stage="Stage 4"
                  endpoints={['GET /api/student/mess-menu']}
                />
              }
            />
          </Route>

          {/* =============================================================== */}
          {/* 4. ACCOUNTANT (role: 'accountant')                             */}
          {/* =============================================================== */}
          <Route
            path="/accountant"
            element={
              <ProtectedRoute allowedRoles={[ROLES.ACCOUNTANT]}>
                <AppLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<AccountantDashboard initialTab="overview" />} />
            <Route path="fees" element={<AccountantDashboard initialTab="fees" />} />
            <Route path="defaulters" element={<AccountantDashboard initialTab="defaulters" />} />
            <Route path="receipts" element={<AccountantDashboard initialTab="receipts" />} />
          </Route>

          {/* =============================================================== */}
          {/* 5. SECURITY GUARD DESK (role: 'guard')                          */}
          {/* =============================================================== */}
          <Route
            path="/guard"
            element={
              <ProtectedRoute allowedRoles={[ROLES.GUARD]}>
                <AppLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<GuardDashboard initialTab="overview" />} />
            <Route path="movements" element={<GuardDashboard initialTab="directory" />} />
            <Route path="visitors" element={<GuardDashboard initialTab="visitors" />} />
            <Route path="couriers" element={<GuardDashboard initialTab="overview" />} />
            <Route path="incidents" element={<GuardDashboard initialTab="incidents" />} />
          </Route>

          {/* =============================================================== */}
          {/* 6. MESS MANAGER (role: 'mess')                                 */}
          {/* =============================================================== */}
          <Route
            path="/mess"
            element={
              <ProtectedRoute allowedRoles={[ROLES.MESS]}>
                <AppLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<MessDashboard initialTab="overview" />} />
            <Route path="menu" element={<MessDashboard initialTab="overview" />} />
            <Route path="inventory" element={<MessDashboard initialTab="inventory" />} />
            <Route path="feedback" element={<MessDashboard initialTab="feedback" />} />
          </Route>

          {/* =============================================================== */}
          {/* 7. PARENT / GUARDIAN (role: 'parent')                          */}
          {/* =============================================================== */}
          <Route
            path="/parent"
            element={
              <ProtectedRoute allowedRoles={[ROLES.PARENT]}>
                <AppLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<ParentDashboard />} />
            <Route
              path="attendance"
              element={
                <PlaceholderView
                  title="Ward Campus Movement & Gate Telemetry"
                  description="Real-time chronological timeline of your child's entry and exit timestamps through the main gate."
                  stage="Stage 4"
                  endpoints={['GET /api/parent/child-attendance']}
                />
              }
            />
            <Route
              path="fees"
              element={
                <PlaceholderView
                  title="Ward Fee Statements & Payment Receipts"
                  description="View assigned hostel fees, payment due dates, and verified payment receipt records."
                  stage="Stage 4"
                  endpoints={['GET /api/parent/child-fees']}
                />
              }
            />
            <Route
              path="leaves"
              element={
                <PlaceholderView
                  title="Leave Applications & Parental Consent"
                  description="Inspect leave and outpass applications submitted by your child, and grant official parental consent."
                  stage="Stage 4"
                  endpoints={['GET /api/parent/child-leaves', 'POST /api/parent/leave-consent']}
                />
              }
            />
            <Route
              path="welfare"
              element={
                <PlaceholderView
                  title="Welfare Inquiries & Concerns"
                  description="Directly submit student welfare, health, or dietary inquiries to the hostel administration."
                  stage="Stage 4"
                  endpoints={['GET /api/parent/welfare-concerns', 'POST /api/parent/welfare-concerns']}
                />
              }
            />
          </Route>

          {/* Fallback 404 Route */}
          <Route path="*" element={<NotFound />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
