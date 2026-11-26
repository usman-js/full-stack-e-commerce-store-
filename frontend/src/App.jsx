import { useMemo, useState } from "react";
import Checkout from "./components/Checkout";

// Demo catalogue so the checkout + payments can be tested end to end.
// When a real Product API exists, load these from Django instead.
const PRODUCTS = [
  { id: 1, name: "Wireless Headphones", price: 59.99 },
  { id: 2, name: "Smart Watch", price: 129.99 },
  { id: 3, name: "Leather Wallet", price: 39.99 },
];

const money = (n) => `$${n.toFixed(2)}`;

export default function App() {
  const [cart, setCart] = useState({}); // {productId: quantity}
  const [paidOrderId, setPaidOrderId] = useState(null);

  const add = (id) => setCart((c) => ({ ...c, [id]: (c[id] || 0) + 1 }));
  const remove = (id) =>
    setCart((c) => {
      const next = { ...c };
      delete next[id];
      return next;
    });

  const items = useMemo(
    () =>
      Object.entries(cart).map(([id, quantity]) => {
        const p = PRODUCTS.find((x) => x.id === Number(id));
        return { name: p.name, price: p.price.toFixed(2), quantity };
      }),
    [cart]
  );
  const total = items.reduce((sum, i) => sum + Number(i.price) * i.quantity, 0);

  if (paidOrderId) {
    return (
      <main style={{ fontFamily: "sans-serif", padding: 24 }}>
        <h1>Payment successful</h1>
        <p>
          Thank you! Your order #{paidOrderId} is paid. You can see it in the
          Django admin under Orders.
        </p>
        <button
          onClick={() => {
            setCart({});
            setPaidOrderId(null);
          }}
        >
          Continue shopping
        </button>
      </main>
    );
  }

  return (
    <main
      style={{
        fontFamily: "sans-serif",
        padding: 24,
        display: "grid",
        gridTemplateColumns: "1fr 380px",
        gap: 32,
        alignItems: "start",
      }}
    >
      <section>
        <h1>Full-Stack E-Commerce Store</h1>
        <div style={{ display: "grid", gap: 12 }}>
          {PRODUCTS.map((p) => (
            <div
              key={p.id}
              style={{
                border: "1px solid #ddd",
                borderRadius: 8,
                padding: 16,
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <div>
                <strong>{p.name}</strong>
                <div>{money(p.price)}</div>
              </div>
              <button onClick={() => add(p.id)}>Add to cart</button>
            </div>
          ))}
        </div>
      </section>

      <aside
        style={{ border: "1px solid #ddd", borderRadius: 8, padding: 16 }}
      >
        <h2>Your cart</h2>
        {items.length === 0 && <p>Your cart is empty.</p>}
        {items.map((i) => (
          <div
            key={i.name}
            style={{ display: "flex", justifyContent: "space-between" }}
          >
            <span>
              {i.name} x {i.quantity}
            </span>
            <span>{money(Number(i.price) * i.quantity)}</span>
          </div>
        ))}
        {items.length > 0 && (
          <>
            <hr />
            <div style={{ display: "flex", justifyContent: "space-between" }}>
              <strong>Total</strong>
              <strong>{money(total)}</strong>
            </div>
            <div style={{ marginTop: 8 }}>
              {Object.keys(cart).map((id) => {
                const p = PRODUCTS.find((x) => x.id === Number(id));
                return (
                  <button
                    key={id}
                    onClick={() => remove(id)}
                    style={{ marginRight: 8 }}
                  >
                    Remove {p.name}
                  </button>
                );
              })}
            </div>
            <h3 style={{ marginTop: 20 }}>Checkout</h3>
            <Checkout items={items} onSuccess={setPaidOrderId} />
          </>
        )}
      </aside>
    </main>
  );
}
