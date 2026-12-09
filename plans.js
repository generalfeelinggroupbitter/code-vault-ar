// Code Vault plans (owner, 9 Dec 2026 17:37): Free 3 scans, Plus $5 a month, Unlimited $9.99 a month (USD).
// Subscriptions are paid through the App Store and Google Play once the store apps launch. Until then everyone is on Free.
// Plans live under Code Name (hub.html#me/plans).
(function () {
  const PLANS = [
    { id: "free", name: "Free", price: 0, per: "", scans: 3, groups: 1, tag: "",
      perks: ["3 free scans to try Scan & Check", "Join 1 public base", "Unlimited AR with your own slabs"] },
    { id: "plus", name: "Plus", price: 5, per: "month", scans: 30, groups: 3, tag: "",
      perks: ["30 scans a month", "Access to your digital vault", "Join up to 3 public bases", "Start your own public base"] },
    { id: "unlimited", name: "Unlimited", price: 9.99, per: "month", scans: Infinity, groups: Infinity, tag: "★ Best value", day: "That's about 33¢ a day",
      perks: ["Unlimited scans, scan every slab you see", "Access to your digital vault", "Join as many public bases as you like", "Start your own public base", "Price alerts on slabs you watch (coming soon)", "Unlimited badge on your @name"] },
  ];
  const get = (k, d) => { try { return localStorage.getItem(k) || d; } catch (e) { return d; } };
  const tier = () => { const t = get("cv.plan", "free"); return PLANS.some((p) => p.id === t) ? t : "free"; };
  const plan = () => PLANS.find((p) => p.id === tier());
  const price = (p) => (p.price ? "$" + (p.price % 1 ? p.price.toFixed(2) : p.price) : "$0");
  window.CVPlans = { PLANS, tier, plan, price, PLANS_URL: "hub.html#me/plans",
    LAUNCH_NOTE: "Subscriptions open when Code Vault launches on the App Store and Google Play. You'll pay through your Apple or Google account, and you can manage or cancel any time here." };
})();
