/**
 * Role Constants and Navigation Mapping.
 * 
 * CRITICAL VERIFICATION:
 * - The Warden role identifier in SQLite/backend is 'admin'.
 * - The Security Guard role identifier is 'guard'.
 * - The Mess Manager role identifier is 'mess'.
 */
export const ROLES = {
  OWNER: 'owner',
  WARDEN: 'admin',      // Verified: 'karan' has role 'admin'
  STUDENT: 'student',
  ACCOUNTANT: 'accountant',
  GUARD: 'guard',        // Verified: 'guard' has role 'guard'
  MESS: 'mess',          // Verified: 'mess' has role 'mess'
  PARENT: 'parent',
};

export const ROLE_DISPLAY_NAMES = {
  [ROLES.OWNER]: 'Owner / Executive Director',
  [ROLES.WARDEN]: 'Hostel Warden / Administrator',
  [ROLES.STUDENT]: 'Student Resident',
  [ROLES.ACCOUNTANT]: 'Accountant',
  [ROLES.GUARD]: 'Security Guard',
  [ROLES.MESS]: 'Mess Manager',
  [ROLES.PARENT]: 'Parent / Guardian',
};

export const ROLE_DASHBOARD_ROUTES = {
  [ROLES.OWNER]: '/owner',
  [ROLES.WARDEN]: '/warden',
  [ROLES.STUDENT]: '/student',
  [ROLES.ACCOUNTANT]: '/accountant',
  [ROLES.GUARD]: '/guard',
  [ROLES.MESS]: '/mess',
  [ROLES.PARENT]: '/parent',
};

/**
 * Role-Based Navigation Items.
 * Exactly mapped to backend role capabilities and routes.
 */
export const ROLE_NAV_ITEMS = {
  [ROLES.OWNER]: [
    { label: 'Overview', path: '/owner', icon: 'LayoutDashboard', end: true },
    { label: 'Financial Ledger', path: '/owner/expenses', icon: 'Receipt' },
    { label: 'Staff Management', path: '/owner/staff', icon: 'Users' },
    { label: 'Notices & Audit', path: '/owner/notices', icon: 'ScrollText' },
  ],
  [ROLES.WARDEN]: [
    { label: 'Overview', path: '/warden', icon: 'LayoutDashboard', end: true },
    { label: 'Rooms & Allocations', path: '/warden/rooms', icon: 'BedDouble' },
    { label: 'Student Directory', path: '/warden/students', icon: 'Users' },
    { label: 'Attendance Register', path: '/warden/attendance', icon: 'CalendarCheck' },
    { label: 'Complaints', path: '/warden/complaints', icon: 'AlertCircle' },
    { label: 'Leave Reviews', path: '/warden/leaves', icon: 'FileText' },
  ],
  [ROLES.STUDENT]: [
    { label: 'Overview', path: '/student', icon: 'LayoutDashboard', end: true },
    { label: 'Profile', path: '/student/profile', icon: 'User' },
    { label: 'Fees & Invoices', path: '/student/fees', icon: 'CreditCard' },
    { label: 'Attendance Log', path: '/student/attendance', icon: 'CalendarCheck' },
    { label: 'Complaints', path: '/student/complaints', icon: 'AlertCircle' },
    { label: 'Leave Applications', path: '/student/leaves', icon: 'FileText' },
    { label: 'Dining Menu', path: '/student/menu', icon: 'Utensils' },
  ],
  [ROLES.ACCOUNTANT]: [
    { label: 'Overview', path: '/accountant', icon: 'LayoutDashboard', end: true },
    { label: 'Fee Collection', path: '/accountant/fees', icon: 'CreditCard' },
    { label: 'Defaulters List', path: '/accountant/defaulters', icon: 'UserX' },
    { label: 'Payment Receipts', path: '/accountant/receipts', icon: 'Receipt' },
  ],
  [ROLES.GUARD]: [
    { label: 'Gate Desk Overview', path: '/guard', icon: 'Shield' },
    { label: 'Student Movements', path: '/guard/movements', icon: 'ArrowLeftRight' },
    { label: 'Visitor Passes', path: '/guard/visitors', icon: 'UserCheck' },
    { label: 'Couriers & Parcels', path: '/guard/couriers', icon: 'Package' },
    { label: 'Incidents & Shift', path: '/guard/incidents', icon: 'ClipboardList' },
  ],
  [ROLES.MESS]: [
    { label: 'Dining Overview', path: '/mess', icon: 'UtensilsCrossed' },
    { label: 'Weekly Menu Planner', path: '/mess/menu', icon: 'Calendar' },
    { label: 'Ration Stock', path: '/mess/inventory', icon: 'Boxes' },
    { label: 'Feedback & Diets', path: '/mess/feedback', icon: 'MessageSquareHeart' },
  ],
  [ROLES.PARENT]: [
    { label: 'Ward Overview', path: '/parent', icon: 'UserCheck' },
    { label: 'Gate Telemetry', path: '/parent/attendance', icon: 'Clock' },
    { label: 'Invoices & Receipts', path: '/parent/fees', icon: 'CreditCard' },
    { label: 'Leave Consent', path: '/parent/leaves', icon: 'FileSignature' },
    { label: 'Welfare Concerns', path: '/parent/welfare', icon: 'HelpCircle' },
  ],
};
