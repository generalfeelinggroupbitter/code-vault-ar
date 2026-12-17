// Code Vault plans (owner, 9 Dec 2026 17:37; vault and AR wording 18:14; 17 Dec 2026 15:23: Free 10 scans and 10 slabs, Plus 50 scans and 50 slabs): Free 10 scans, Plus $5 a month, Unlimited $9.99 a month (USD).
// Subscriptions are paid through the App Store and Google Play once the store apps launch. Until then everyone is on Free.
// Plans live under Code Name (hub.html#me/plans).
(function () {
  const PLANS = [
    { id: "free", name: "Free", price: 0, per: "", scans: 10, vault: 10, groups: 1, tag: "",
      perks: ["10 free scans to try Scan & Check", "Add 10 slabs to your vault", "Access to AR mode with your slabs", "Join 1 public base"] },
    { id: "plus", name: "Plus", price: 5, per: "month", scans: 50, vault: 50, groups: 3, tag: "",
      perks: ["50 scans a month", "Add 50 slabs to your vault", "Access to AR mode with your slabs", "View and tap your friends' slabs in AR", "Join up to 3 public bases", "Start your own public base", "Start at Silver in every base"] },
    { id: "unlimited", name: "Unlimited", price: 9.99, per: "month", scans: Infinity, vault: Infinity, groups: Infinity, tag: "Best value", day: "About 33¢ a day",
      perks: ["Unlimited scans, scan every slab you see", "Add all your slabs to your vault", "Access to AR mode with your slabs", "View and tap your friends' slabs in AR", "Join as many public bases as you like", "Start your own public base", "Start at Gold in every base", "Price alerts on slabs you watch (coming soon)", "Unlimited badge on your @name"] },
    // 11 Dec 2026 (owner): Creator, everything unlimited, only unlocked with a Creator code (checked on the server). Not for sale, so it's hidden from the list.
    { id: "creator", name: "Creator", price: 0, per: "", scans: Infinity, vault: Infinity, groups: Infinity, tag: "Creator", hidden: true,
      day: "Unlimited, free for 10 years", perks: ["Everything in Unlimited, free for 10 years", "Unlimited scans and slabs", "Join and start as many bases as you like", "The Creator badge on your @name", "Given by Code Vault to partner creators"] },
  ];
  const get = (k, d) => { try { return localStorage.getItem(k) || d; } catch (e) { return d; } };
  const tier = () => { const t = get("cv.plan", "free"), u = get("cv.planUntil", ""); if (u && Date.parse(u) < Date.now()) return "free";   // a redeemed code ends on its date
    return PLANS.some((p) => p.id === t) ? t : "free"; };
  const until = () => { const u = get("cv.planUntil", ""); return u && Date.parse(u) > Date.now() ? new Date(u) : null; };
  const plan = () => PLANS.find((p) => p.id === tier());
  const floorOf = (t) => ({ plus: 20, unlimited: 50, creator: 50 })[t] || 0;   // badge points a plan starts you at: Plus = 🥈 Silver (20), Unlimited = 🥇 Gold (50)
  const price = (p) => p.id === "creator" ? "Free" : (p.price ? "$" + (p.price % 1 ? p.price.toFixed(2) : p.price) : "$0");
  const unlimited = () => tier() === "unlimited" || tier() === "creator";
  window.CVPlans = { PLANS, tier, until, plan, price, floorOf, unlimited, PLANS_URL: "hub.html#me/plans",
    LAUNCH_NOTE: "Subscriptions open when Code Vault launches on the App Store and Google Play. You'll pay through your Apple or Google account, and you can manage or cancel any time here." };
})();
