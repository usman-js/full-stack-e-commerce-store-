import { useEffect, useState } from "react";
import { PayPalScriptProvider, PayPalButtons } from "@paypal/react-paypal-js";

const API = "http://localhost:8000/api";

// Checkout with two payment options, both powered by PayPal:
//  - "PayPal" button: buyer pays with their PayPal account
//  - "Card" button: buyer pays by debit/credit card (no PayPal account needed)
// Money is only captured after our Django backend verifies the order.
export default function Checkout({ items, onSuccess }) {
  const [config, setConfig] = useState(null);
  const [message, setMessage] = useState("");

  useEffect(() => {
    fetch(`${API}/payments/config/`)
      .then((r) => r.json())
      .then(setConfig)
      .catch(() =>
        setMessage("Could not reach the backend. Is Django running on port 8000?")
      );
  }, []);

  if (!config) return <p>{message || "Loading payment options..."}</p>;

  if (!config.clientId) {
    return (
      <p>
        PayPal is not configured yet. Add PAYPAL_CLIENT_ID and
        PAYPAL_CLIENT_SECRET to <code>backend/.env</code> (see PAYMENTS.md).
      </p>
    );
  }

  const createOrder = async () => {
    const res = await fetch(`${API}/payments/paypal/create-order/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ items, currency: config.currency }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Could not create the order");
    return data.id; // PayPal order id
  };

  const onApprove = async (data) => {
    const res = await fetch(`${API}/payments/paypal/capture-order/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ paypalOrderId: data.orderID }),
    });
    const result = await res.json();
    if (res.ok && result.status === "paid") {
      onSuccess(result.orderId);
    } else {
      setMessage(result.detail || "Payment could not be completed.");
    }
  };

  const onError = () =>
    setMessage("Something went wrong with the payment. Please try again.");

  return (
    <div style={{ maxWidth: 420 }}>
      <PayPalScriptProvider
        options={{ clientId: config.clientId, currency: config.currency, intent: "capture" }}
      >
        <p style={{ fontWeight: 600, margin: "12px 0 6px" }}>Pay with PayPal</p>
        <PayPalButtons
          fundingSource="paypal"
          createOrder={createOrder}
          onApprove={onApprove}
          onError={onError}
          forceReRender={[JSON.stringify(items)]}
        />
        <p style={{ fontWeight: 600, margin: "16px 0 6px" }}>
          Or pay by debit / credit card
        </p>
        <PayPalButtons
          fundingSource="card"
          createOrder={createOrder}
          onApprove={onApprove}
          onError={onError}
          forceReRender={[JSON.stringify(items)]}
        />
      </PayPalScriptProvider>
      {message && (
        <p role="alert" style={{ color: "crimson" }}>
          {message}
        </p>
      )}
    </div>
  );
}
