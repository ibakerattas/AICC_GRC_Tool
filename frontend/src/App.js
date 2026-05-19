import React, { useState } from "react";
import { BrowserRouter, Routes, Route, Link, Navigate } from "react-router-dom";
import api, { setAuthToken } from "./utils/api";

function Login({ onLogin }) {
  const [form, setForm] = useState({ username: "admin", password: "admin123" });
  const [error, setError] = useState("");
  async function submit(e) {
    e.preventDefault();
    try {
      const body = new URLSearchParams();
      body.append("username", form.username);
      body.append("password", form.password);
      const res = await api.post("/auth/token", body);
      setAuthToken(res.data.access_token);
      onLogin(res.data.access_token);
    } catch { setError("Login failed"); }
  }
  return <div style={{maxWidth:420, margin:"80px auto", padding:24, border:"1px solid #ddd"}}>
    <h2>AICC GRC Login</h2>
    <form onSubmit={submit}>
      <input style={{width:"100%", marginBottom:8}} value={form.username} onChange={e=>setForm({...form,username:e.target.value})}/>
      <input style={{width:"100%", marginBottom:8}} type="password" value={form.password} onChange={e=>setForm({...form,password:e.target.value})}/>
      <button>Login</button>
    </form>{error && <p style={{color:"red"}}>{error}</p>}
    <p style={{fontSize:12}}>Seed: admin / admin123</p>
  </div>;
}

function Layout({ children, logout }) {
  const links = [["/risks","Risks"],["/controls","Compliance"],["/calendar","Calendar"],["/vendors","Vendors"],["/policies","Policies"],["/campaigns","Campaigns"]];
  return <div style={{display:"flex", minHeight:"100vh", fontFamily:"Arial"}}>
    <aside style={{width:240, background:"#0f172a", color:"#fff", padding:20}}>
      <h3>AICC GRC</h3>{links.map(([to,label])=><div key={to} style={{margin:"12px 0"}}><Link style={{color:"#fff"}} to={to}>{label}</Link></div>)}
      <button onClick={logout}>Logout</button>
    </aside><main style={{flex:1, padding:24}}>{children}</main>
  </div>;
}

function Page({ title, endpoint, cols }) {
  const [rows, setRows] = React.useState([]);
  React.useEffect(()=>{api.get(endpoint).then(r=>setRows(Array.isArray(r.data) ? r.data : r.data.upcoming || [])).catch(()=>setRows([]))},[endpoint]);
  return <><h2>{title}</h2><table border="1" cellPadding="6" style={{borderCollapse:"collapse", width:"100%"}}>
    <thead><tr>{cols.map(c=><th key={c}>{c}</th>)}</tr></thead>
    <tbody>{rows.map((r,i)=><tr key={i}>{cols.map(c=><td key={c}>{String(r[c] ?? "")}</td>)}</tr>)}</tbody>
  </table></>;
}

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const logout = () => { setAuthToken(null); setToken(null); };
  if (!token) return <Login onLogin={setToken}/>;
  return <BrowserRouter><Layout logout={logout}><Routes>
    <Route path="/" element={<Navigate to="/risks"/>}/>
    <Route path="/risks" element={<Page title="Risk Register" endpoint="/risk/" cols={["id","title","owner","department","likelihood","impact","score","status"]}/>}/>
    <Route path="/controls" element={<Page title="Compliance Controls" endpoint="/compliance/" cols={["id","name","framework","domain","owner","frequency","status","next_due"]}/>}/>
    <Route path="/calendar" element={<Page title="Compliance Calendar" endpoint="/compliance/calendar?days=45" cols={["id","name","framework","owner","next_due"]}/>}/>
    <Route path="/vendors" element={<Page title="Vendors" endpoint="/tprm/vendors" cols={["id","name","category","criticality","owner","status","inherent_risk","residual_risk"]}/>}/>
    <Route path="/policies" element={<Page title="Policies" endpoint="/policy/" cols={["id","title","owner","department","version","status","review_date"]}/>}/>
    <Route path="/campaigns" element={<Page title="Attestation Campaigns" endpoint="/attestation-campaigns/" cols={["id","title","policy_id","audience","owner","due_date","status"]}/>}/>
  </Routes></Layout></BrowserRouter>;
}
