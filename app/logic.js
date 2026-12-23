/* Simuverse suburb — pure logic (no DOM, no React).
   Shared by the PWA (index.html) and testable in Node.
   All numbers come from suburb.json at runtime; nothing is hard-coded here
   except the model's own assumptions, which are labelled ESTIMATE. */
(function (root) {
  "use strict";

  // Hourly share of a day's trips. Peaks 07:30-09:00 and 17:00-18:30.
  // ESTIMATE — same table as notebooks/traffic-experiments.ipynb, v0 model.
  var HOURLY_SHARE = {0:0.005,1:0.002,2:0.001,3:0.001,4:0.002,5:0.01,6:0.03,7:0.09,8:0.11,9:0.06,
    10:0.05,11:0.05,12:0.06,13:0.05,14:0.05,15:0.05,16:0.06,17:0.10,18:0.09,
    19:0.05,20:0.04,21:0.03,22:0.005,23:0.004};

  // Street capacity used by the congestion multiplier (trips/hour).
  // Fallback only: the value in suburb.json (traffic_model) wins when present.
  // ESTIMATE — model assumption, not a measured value.
  var STREET_CAPACITY_TRIPS_PER_HOUR = 40;

  // Effective capacity: suburb.json traffic_model, else the fallback above.
  function streetCapacity(data) {
    var tm = (data && data.traffic_model) || {};
    var c = tm.street_capacity_trips_per_hour;
    return (typeof c === "number" && c > 0) ? c : STREET_CAPACITY_TRIPS_PER_HOUR;
  }

  function nodeMap(data) {
    var m = {};
    data.nodes.forEach(function (n) { m[n.id] = n; });
    return m;
  }

  function streetMap(data) {
    var m = {};
    data.streets.forEach(function (s) { m[s.id] = s; });
    return m;
  }

  // Adjacency list, skipping closed streets. Edge weight = street minutes.
  function adjacency(data, closed) {
    closed = closed || {};
    var adj = {};
    data.streets.forEach(function (s) {
      if (closed[s.id] || s.closed) return;
      (adj[s.from] = adj[s.from] || []).push({ to: s.to, minutes: s.minutes, id: s.id });
      if (s.two_way) (adj[s.to] = adj[s.to] || []).push({ to: s.from, minutes: s.minutes, id: s.id });
    });
    return adj;
  }

  // Dijkstra: shortest time between two nodes. Returns {minutes, streets} or null.
  function shortestLeg(data, from, to, closed) {
    var adj = adjacency(data, closed);
    var dist = {}, prev = {}, visited = {};
    dist[from] = 0;
    for (;;) {
      var u = null, best = Infinity;
      Object.keys(dist).forEach(function (k) {
        if (!visited[k] && dist[k] < best) { best = dist[k]; u = k; }
      });
      if (u === null) return null;
      if (u === to) break;
      visited[u] = true;
      (adj[u] || []).forEach(function (e) {
        var nd = dist[u] + e.minutes;
        if (dist[e.to] === undefined || nd < dist[e.to]) {
          dist[e.to] = nd; prev[e.to] = { from: u, street: e.id };
        }
      });
    }
    if (dist[to] === undefined) return null;
    var streets = [], cur = to;
    while (cur !== from) { streets.unshift(prev[cur].street); cur = prev[cur].from; }
    return { minutes: dist[to], streets: streets };
  }

  // Minutes + street ids for a full route path. Returns null if any leg is cut off.
  function routeMinutes(data, path, closed) {
    var total = 0, used = [];
    for (var i = 0; i < path.length - 1; i++) {
      var leg = shortestLeg(data, path[i], path[i + 1], closed);
      if (!leg) return null;
      total += leg.minutes; used = used.concat(leg.streets);
    }
    return { minutes: total, streets: used };
  }

  // For every route: base minutes and streets used (no closures).
  function routeBase(data) {
    var out = {};
    data.vehicles.routes.forEach(function (r) {
      out[r.id] = routeMinutes(data, r.path, {});
    });
    return out;
  }

  // Trips per street for a given hour (0-23), from the routes' trips_per_day.
  function streetLoad(data, base, hour) {
    var share = HOURLY_SHARE[hour] || 0;
    var load = {};
    data.vehicles.routes.forEach(function (r) {
      var info = base[r.id];
      if (!info) return;
      info.streets.forEach(function (sid) {
        load[sid] = (load[sid] || 0) + r.trips_per_day * share;
      });
    });
    return load;
  }

  // Average trip time (minutes) across all routes for a given hour.
  // Congestion multiplier per street: 1 + 0.5 * (load / capacity). ESTIMATE model.
  // Capacity comes from suburb.json (traffic_model); 8 trips/h since 2026-12-23.
  function avgTripMinutes(data, base, hour) {
    var cap = streetCapacity(data);
    var load = streetLoad(data, base, hour);
    var totTrips = 0, totMin = 0;
    data.vehicles.routes.forEach(function (r) {
      var info = base[r.id];
      if (!info) return;
      var share = HOURLY_SHARE[hour] || 0;
      var trips = r.trips_per_day * share;
      var infl = 1;
      if (info.streets.length) {
        var s = 0;
        info.streets.forEach(function (sid) { s += 1 + 0.5 * ((load[sid] || 0) / cap); });
        infl = s / info.streets.length;
      }
      totTrips += trips; totMin += trips * info.minutes * infl;
    });
    return totTrips ? totMin / totTrips : 0;
  }

  // Modelled vehicle count passing a camera's street in a given hour.
  // ESTIMATE — model output, not a live feed (no live feed exists yet).
  function cameraCount(data, base, camera, hour) {
    var load = streetLoad(data, base, hour);
    return load[camera.street] || 0;
  }

  // Detour verdict for closing a set of streets, per the rule in suburb.json.
  // Returns rows: {route, baseMin, detourMin, extraMin, extraPct, verdict}.
  // Verdict FAIL if no route, or extra > max_minutes, or extraPct > max_pct.
  function detourVerdict(data, closed) {
    var rule = data.detour_rule || { max_minutes: 5, max_pct: 30 };
    var rows = [];
    data.vehicles.routes.forEach(function (r) {
      var base = routeMinutes(data, r.path, {});
      var detour = routeMinutes(data, r.path, closed);
      if (!base) { rows.push({ route: r.id, baseMin: null, detourMin: null, extraMin: null, extraPct: null, verdict: "FAIL" }); return; }
      if (!detour) { rows.push({ route: r.id, baseMin: base.minutes, detourMin: null, extraMin: null, extraPct: null, verdict: "FAIL" }); return; }
      var extra = detour.minutes - base.minutes;
      var pct = base.minutes ? (extra / base.minutes) * 100 : 0;
      var ok = extra <= rule.max_minutes && pct <= rule.max_pct;
      rows.push({ route: r.id, baseMin: base.minutes, detourMin: detour.minutes,
        extraMin: extra, extraPct: Math.round(pct * 10) / 10, verdict: ok ? "PASS" : "FAIL" });
    });
    return rows;
  }

  // Polyline points for a route (node coordinates), for drawing + vehicle dots.
  function routePoints(data, path) {
    var nodes = nodeMap(data);
    return path.map(function (id) { return { id: id, x: nodes[id].x, y: nodes[id].y }; });
  }

  var api = {
    HOURLY_SHARE: HOURLY_SHARE,
    STREET_CAPACITY_TRIPS_PER_HOUR: STREET_CAPACITY_TRIPS_PER_HOUR,
    streetCapacity: streetCapacity,
    nodeMap: nodeMap, streetMap: streetMap,
    shortestLeg: shortestLeg, routeMinutes: routeMinutes, routeBase: routeBase,
    streetLoad: streetLoad, avgTripMinutes: avgTripMinutes,
    cameraCount: cameraCount, detourVerdict: detourVerdict, routePoints: routePoints
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.SimuLogic = api;
})(typeof window !== "undefined" ? window : globalThis);
