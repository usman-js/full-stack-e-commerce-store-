# Payments - PayPal + Card

The checkout accepts **PayPal** and **debit/credit card** payments. Both run
through PayPal: the card option is PayPal's card button, so one integration
covers both - no separate card gateway needed.

## How the flow works

1. The buyer clicks a payment button on the checkout page
   (`frontend/src/components/Checkout.jsx`).
2. The frontend asks Django to create the order:
   `POST /api/payments/paypal/create-order/` - Django saves a local `Order`
   (status `pending`), creates a PayPal order, and returns its id.
3. The buyer approves in the PayPal popup - with their PayPal account, or by
   entering card details in the card button.
4. The frontend calls `POST /api/payments/paypal/capture-order/` - Django
   captures the money with PayPal, checks the captured amount matches the
   order total, and marks the `Order` as `paid` (with the payer's email).

The PayPal **secret never reaches the browser**. The frontend only ever sees
the public Client ID, via `GET /api/payments/config/`.

## API keys you need (only one account: PayPal)

1. Go to https://developer.paypal.com/dashboard/ and sign in with your
   PayPal account.
2. Open **Apps & Credentials** -> **Create App** (name it anything, e.g.
   "E-Commerce Store").
3. Copy the **Client ID** and **Secret** from the **Sandbox** tab.
4. Put them in `backend/.env`:

   ```
   PAYPAL_CLIENT_ID=your-sandbox-client-id
   PAYPAL_CLIENT_SECRET=your-sandbox-secret
   PAYPAL_MODE=sandbox
   PAYPAL_CURRENCY=USD
   ```

Sandbox money is fake - test freely. Create sandbox buyer/seller accounts
under **Sandbox -> Accounts** on the same dashboard to test a full purchase.

When you are ready for real money: switch to the app's **Live** tab keys and
set `PAYPAL_MODE=live`. Note: receiving live card payments may require a
PayPal business account and can depend on your country.

## Run it locally

Backend (terminal 1):

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows (source venv/bin/activate on Mac/Linux)
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Frontend (terminal 2):

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 - add products to the cart and check out.

## Where things live

| Piece | File |
| --- | --- |
| Order record (items, total, status, payer) | `backend/store/models.py` |
| Payment endpoints | `backend/store/views.py` |
| PayPal API calls | `backend/store/paypal_client.py` |
| API routes (`/api/payments/...`) | `backend/store/urls.py` |
| PayPal + CORS settings | `backend/backend/settings.py` |
| Checkout UI (PayPal + card buttons) | `frontend/src/components/Checkout.jsx` |
| Demo shop + cart | `frontend/src/App.jsx` |

Orders appear in the Django admin (`/admin/`, Orders section) once you create
a superuser with `python manage.py createsuperuser`.

## Known next steps (not built yet)

- The demo catalogue in `App.jsx` is hard-coded sample data. A real store
  needs Product models + a products API, and prices must then be read from
  the database server-side (today the total is computed from the request's
  item prices - fine for testing, not for production).
- `backend/.env` should never be committed to Git - it is in this repo's
  history; rotate any real secrets in it and add `.env` to `.gitignore`.
