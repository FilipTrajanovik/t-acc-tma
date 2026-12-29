"use client";

import { useState } from "react";
import { api, type Product } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useLiveQuery } from "@/lib/useLiveQuery";
import { formatMoney } from "@/lib/money";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";
import { NavBar } from "@/components/NavBar";

const EMPTY_DRAFT = { name: "", price: "", image: null as File | null };

export default function ShopPage() {
  const { session } = useAuth();
  const [products, setProducts] = useState<Product[]>([]);
  const canManage = session?.role === "owner" || session?.role === "superadmin";

  const [draft, setDraft] = useState(EMPTY_DRAFT);
  const [creating, setCreating] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editDraft, setEditDraft] = useState(EMPTY_DRAFT);
  const [status, setStatus] = useState<string | null>(null);

  function loadProducts() {
    if (!session) return;
    api.listProducts(session.token).then(setProducts).catch(() => setProducts([]));
  }

  useLiveQuery(loadProducts, [session]);

  async function handleCreate() {
    if (!session || !draft.name.trim() || !draft.image) return;
    const priceCents = Math.round(Number(draft.price) * 100);
    if (!Number.isFinite(priceCents) || priceCents < 0) {
      setStatus("Enter a valid price.");
      return;
    }
    setCreating(true);
    try {
      await api.createProduct(session.token, draft.name.trim(), priceCents, draft.image);
      setDraft(EMPTY_DRAFT);
      loadProducts();
    } catch (err) {
      setStatus(err instanceof Error ? err.message : "Could not add product.");
    } finally {
      setCreating(false);
    }
  }

  function startEdit(product: Product) {
    setEditingId(product.id);
    setEditDraft({ name: product.name, price: (product.price_cents / 100).toString(), image: null });
  }

  async function handleSaveEdit(productId: number) {
    if (!session) return;
    const priceCents = Math.round(Number(editDraft.price) * 100);
    if (!Number.isFinite(priceCents) || priceCents < 0) {
      setStatus("Enter a valid price.");
      return;
    }
    try {
      await api.updateProduct(session.token, productId, editDraft.name.trim(), priceCents, editDraft.image);
      setEditingId(null);
      loadProducts();
    } catch (err) {
      setStatus(err instanceof Error ? err.message : "Could not save product.");
    }
  }

  async function handleDelete(productId: number) {
    if (!session) return;
    try {
      await api.deleteProduct(session.token, productId);
      loadProducts();
    } catch (err) {
      setStatus(err instanceof Error ? err.message : "Could not delete product.");
    }
  }

  if (!session) return null;

  return (
    <main className="mx-auto max-w-md space-y-4 p-6 pt-20">
      <h1 className="text-2xl font-semibold text-navy-deep">Shop</h1>

      {status && <p className="text-sm text-red-600">{status}</p>}

      {canManage && (
        <Card className="space-y-3">
          <h2 className="font-medium text-navy-deep">Add a product</h2>
          <input
            type="text"
            placeholder="Name"
            value={draft.name}
            onChange={(e) => setDraft((d) => ({ ...d, name: e.target.value }))}
            className="w-full rounded-control border border-beige px-3 py-2 text-sm"
          />
          <input
            type="file"
            accept="image/*"
            onChange={(e) => setDraft((d) => ({ ...d, image: e.target.files?.[0] ?? null }))}
            className="w-full text-sm"
          />
          <div className="relative">
            <span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-sm text-text-muted">$</span>
            <input
              type="number"
              placeholder="Price"
              value={draft.price}
              onChange={(e) => setDraft((d) => ({ ...d, price: e.target.value }))}
              className="w-full rounded-control border border-beige py-2 pl-7 pr-3 text-sm"
            />
          </div>
          <Button onClick={handleCreate} disabled={creating} className="w-full">
            {creating ? "Adding…" : "Add product"}
          </Button>
        </Card>
      )}

      {products.length === 0 && <p className="text-sm text-text-muted">No products yet.</p>}

      <div className="grid grid-cols-2 gap-3">
        {products.map((product) =>
          editingId === product.id ? (
            <Card key={product.id} className="col-span-2 space-y-2">
              <input
                type="text"
                value={editDraft.name}
                onChange={(e) => setEditDraft((d) => ({ ...d, name: e.target.value }))}
                className="w-full rounded-control border border-beige px-3 py-2 text-sm"
              />
              <img src={product.image_url} alt="" className="h-20 w-full rounded-control object-cover" />
              <input
                type="file"
                accept="image/*"
                onChange={(e) => setEditDraft((d) => ({ ...d, image: e.target.files?.[0] ?? null }))}
                className="w-full text-sm"
              />
              <p className="text-xs text-text-muted">Leave empty to keep the current image.</p>
              <div className="relative">
                <span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-sm text-text-muted">$</span>
                <input
                  type="number"
                  value={editDraft.price}
                  onChange={(e) => setEditDraft((d) => ({ ...d, price: e.target.value }))}
                  className="w-full rounded-control border border-beige py-2 pl-7 pr-3 text-sm"
                />
              </div>
              <div className="flex gap-2">
                <Button onClick={() => handleSaveEdit(product.id)} className="flex-1">
                  Save
                </Button>
                <Button variant="secondary" onClick={() => setEditingId(null)} className="flex-1">
                  Cancel
                </Button>
              </div>
            </Card>
          ) : (
            <Card key={product.id} className="space-y-2 !p-3">
              <img
                src={product.image_url}
                alt={product.name}
                className="h-28 w-full rounded-control object-cover"
                onError={(e) => {
                  (e.target as HTMLImageElement).style.visibility = "hidden";
                }}
              />
              <p className="truncate text-sm font-medium text-navy-deep">{product.name}</p>
              <p className="text-sm text-text-muted">{formatMoney(product.price_cents, product.currency)}</p>
              {canManage && (
                <div className="flex gap-2 pt-1">
                  <Button variant="secondary" className="flex-1 !px-2 !py-1 text-xs" onClick={() => startEdit(product)}>
                    Edit
                  </Button>
                  <Button
                    variant="secondary"
                    className="flex-1 !px-2 !py-1 text-xs text-red-600"
                    onClick={() => handleDelete(product.id)}
                  >
                    Delete
                  </Button>
                </div>
              )}
            </Card>
          ),
        )}
      </div>

      <NavBar />
    </main>
  );
}
