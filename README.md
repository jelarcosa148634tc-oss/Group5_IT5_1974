# I WISH YOU WASH HERE 

A laundry shop management website built with **Python**, **Streamlit** and **SQLite**.
Customers order laundry online, staff handle the shop counter, and the admin manages
the shop and reads the reports.

> **Group 5 · IT 5 · University of Mindanao**

---

## Project Team

**Project Leader**

| Name | Email | Contact |
|------|-------|---------|
| Elarcosa, Jhonrhane G. | j.elarcosa.148634.tc@umindanao.edu.ph | 09090499624 |

**Project Members**

- Baguio, Lea T.
- Cudal, Ruel Shepherd C.
- Bregole, Stephen John U.
- Guibelondo, Rymich T.
- Gumana, Meryll Jon N.
- Saldo, Roadilyn T.

---

## Two Apps, One Database

| App | Who uses it | Command |
|-----|-------------|---------|
| **Customer website** | Customers | `py -m streamlit run index.py --server.port 8501` |
| **Admin / Staff portal** | Shop staff and the admin | `py -m streamlit run portal.py --server.port 8502` |

Both apps read and write the same SQLite database (`laundry.db`), so an order placed by a
customer shows up for staff and admin right away.

---

## Features

### Customer
- **Customer accounts**: sign up with First Name, Last Name, Gmail and Password, and log in from a
  pop-up in the middle of the screen. Visitors can browse the website, but the New Laundry form is
  locked and shows *"Login first before fill up"*
- **Dashboard**: visitors see a landing page with the live *Today's Laundry Queue*, how it works and
  the services with their prices. Logged in customers see their stat cards, a welcome banner with
  the store status, and a progress tracker for their active orders
- **New Laundry**: choose a service, washing preferences (detergent, separate whites and colors),
  additional services (add-ons) and a payment preference, with a sticky order summary. The First
  Name and Last Name come from the account and are locked
- **One order at a time**: after sending an order, the customer must bring the laundry to the shop
  before sending another one
- **7:00 PM closing time**: the store closes at 7:00 PM. An order that is not brought to the shop
  before 7:00 PM expires, is shown as *Expired* to the customer, and is not counted by staff or
  admin. After 7:00 PM no new order can be sent
- **Order ticket**: after submitting, a ticket shows the order reference, the order details, the
  estimated total, and the closing and expiry time
- **Active Orders**: track the order status, edit or cancel while it is still unpaid. Editing
  includes the add-ons, with an estimated total that updates while choosing
- **Payment**: Unpaid / Paid views. The amount is an estimate until the staff weighs the laundry,
  then it shows the final amount recorded by the staff
- **Today's Order**: a public queue of the shop's orders today, open to visitors, without customer names
- **Header profile**: the customer's First Name and Last Name, an **Edit Profile** pop-up (First Name,
  Last Name, New Password, Retype Password) and a **Log out** button at the bottom of the sidebar
- Services that the admin turned off stay visible but **blurred and not selectable**; when every
  service is off, online ordering shows as closed

### Staff
- **Dashboard**: daily order cards, *Total Recorded Revenue*, *Total Orders*, *Claimed* and a
  **Recent Laundry Orders** list with a **Choose a day** selector (or All Time)
- **Pending Orders** with a search bar
- **Receive Laundry**: weigh the laundry, change the service, detergent or add-ons if the customer
  changes their mind (with a confirmation step), plus **New Walk-In Order** for customers who come
  without ordering online (numbered `WALK-IN-001`, restarting every day)
- **Payments**: unpaid orders split into Online and Walk-In, a **Report Period** filter, record the
  actual payment method, cancel an order, Payment History and Cancelled Orders
- **Update Order Status**: Online Orders and Walk-In Orders views, full order details

### Admin
- **Dashboard**: business overview, *Total Recorded Revenue* per day, Order Status Overview and
  Recent Laundry Orders with a **Choose a day** selector
- **Manage Services**: laundry services, washing preferences, additional services (listed group by
  group) and payment methods; add, edit, activate, deactivate or remove (removal asks for a
  10-second confirmation). A removed service stays removed and disappears from the customer
  website and the reports, while its old orders keep their records
- **Manage Orders** with an Online / Walk-In filter and search
- **Manage Staff**: generate **Staff Access Codes** and see the Staff Directory (*Lastname, Firstname*)
- **Reports**: Report Period (Today, This Week, This Month, This Year, All Time, Custom Date),
  a Sales Performance bar chart with paid sales and cancelled value, pie charts (order type,
  services, washing preferences, each add-on group, payment preference), **Refresh** and
  **Print Report**

### Login and Accounts
- **One login form** for admin and staff; the account decides which pages are shown
- Exactly **one admin account** (enforced by the database)
- Staff create their own account with **Register as Staff** (First Name, Last Name, Email,
  Password, Staff Access Code)
- A Staff Access Code is generated by the admin, works **once** and **expires after 2 hours**
- Passwords of admin, staff and customers are stored as salted PBKDF2-SHA256 hashes, never as plain text
- Temporary lockout after 5 wrong sign-in attempts in the portal
- The customer login stays after a browser refresh, and each customer only sees their own orders

---

## Tech Stack

- Python 3.10+
- [Streamlit](https://streamlit.io/) 1.37 or newer
- SQLite (built into Python)

---

## Getting Started

1. Clone the repository and open the folder.

```bash
git clone <your-repository-url>
cd Group5_IT5_1974
```

2. Install the only dependency.

```bash
pip install streamlit
```

3. Run the customer website.

```bash
py -m streamlit run index.py --server.port 8501
```

4. In a second terminal, run the admin / staff portal.

```bash
py -m streamlit run portal.py --server.port 8502
```

The database and its extra tables are created automatically the first time the apps run.

### Default admin account

The single admin account is created automatically on first run. Its email and password are
defined at the top of `auth_store.py` (`ADMIN_EMAIL`, `ADMIN_PASSWORD`). **Change them before
using the system for real.**

### Creating a staff account

1. Sign in as admin in the portal and open **Manage Staff**.
2. Click **Generate Staff Access Code** and give the code to the new staff member.
3. The staff member opens the portal, clicks **Register as Staff**, fills in the form and enters
   the code (valid for 2 hours, one use).

---

## Project Structure

| File / Folder | Purpose |
|---------------|---------|
| `index.py` | Customer website (entry point) |
| `portal.py` | Admin / Staff portal: login, sidebar, routing (entry point) |
| `database.py` | SQLite connection, orders and services functions |
| `services_guard.py` | Start-up helper that keeps removed or renamed services from coming back |
| `auth_store.py` | Admin and staff accounts, access codes |
| `customer_auth.py` | Customer accounts, login, one-order rule, 7:00 PM expiry, public queue |
| `customer_ui.py` | Customer login pop-up, header profile, Edit Profile |
| `options_store.py` | Washing preferences, add-ons, payment methods (admin managed) |
| `walkin_store.py` | Walk-in orders and their daily numbering |
| `period_bar.py` | Shared Report Period filter and Print button |
| `confirm_remove.py` | Shared confirmation and pop-up dialogs |
| `ui_kit.py` | Shared design: cards, badges, charts, CSS |
| `styles.py` | Global styles |
| `pages/customer_dashboard.py` | Customer: Dashboard and guest landing page |
| `pages/place_order.py` | Customer: New Laundry and order ticket |
| `pages/my_orders.py` | Customer: Active Orders, Payment, Today's Order |
| `pages/staff_dashboard.py` | Staff: Dashboard |
| `pages/pending_orders.py` | Staff: Pending Orders |
| `pages/receive_laundry.py` | Staff: Receive Laundry and Walk-In orders |
| `pages/payments.py` | Staff: Payments |
| `pages/update_status.py` | Staff: Update Order Status |
| `pages/admin_dashboard.py` | Admin: Dashboard |
| `pages/manage_services.py` | Admin: Manage Services |
| `pages/manage_options.py` | Admin: washing preferences, add-ons, payment methods |
| `pages/manage_orders.py` | Admin: Manage Orders |
| `pages/manage_staff.py` | Admin: Manage Staff |
| `pages/reports.py` | Admin: Reports |
| `assets/` | Logos, icons and the login background |

> Keep `laundry.db` out of public repositories if it contains real customer data.

---

## License

This project was made for academic purposes.