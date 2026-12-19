import DatePicker from 'react-datepicker';
import 'react-datepicker/dist/react-datepicker.css';
import React, {useState,useEffect,useMemo,useRef} from 'react';
import {createRoot} from 'react-dom/client';
import {motion,AnimatePresence,MotionConfig} from 'motion/react';
import {AreaChart,Area,BarChart,Bar,CartesianGrid,XAxis,YAxis,Tooltip,ResponsiveContainer,PieChart,Pie,Cell} from 'recharts';
import {LayoutDashboard,Wallet,ReceiptText,ChartNoAxesCombined,Plus,ArrowUpRight,ArrowRight,ArrowDownRight,Search,Sun,Moon,Menu,X,LogOut,ChevronDown,ShieldCheck,ArrowLeft,RefreshCw,Download,Trash2,Pencil,CheckCircle2,AlertCircle,LoaderCircle,Landmark,ShoppingBag,Utensils,Train,Lightbulb,GraduationCap,Film,Ellipsis,Lock,CalendarDays,TrendingUp,IndianRupee,Layers,ChevronLeft,ChevronRight,CircleUserRound,SlidersHorizontal,Eye,EyeOff} from 'lucide-react';
import {request,loadWorkspace} from './api.js';
import {money,localDate,toISO,monthOf,monthName,cents,asAmount,palette,demoSeed,calculateDemo,validateExpense,matchesDuplicate,filteredExpenses,exportCSV} from './data.js';
import './style.css';

const nav=[['Dashboard',LayoutDashboard],['Transactions',ReceiptText],['Budgets',Wallet],['Analytics',ChartNoAxesCombined]];
const catIcons={housing:Landmark,food:Utensils,transport:Train,utilities:Lightbulb,shopping:ShoppingBag,education:GraduationCap,entertainment:Film};
const descriptions={Dashboard:'A clear view of where your money goes.',Transactions:'Manage, filter and export your expenses.',Budgets:'Set a monthly limit and track your progress.',Analytics:'Understand your spending patterns over time.'};
function Brand(){return <div className="brand"><img src="/fintrack.svg" alt=""/><span>Fin<span>Track</span></span></div>}
function Button({children,icon:Icon,variant='primary',...props}){return <button className={'btn '+variant} {...props}>{Icon&&<Icon size={17}/>}<span>{children}</span></button>}
function Empty({text='No transactions yet.',action}){return <div className="empty"><ReceiptText size={30}/><p>{text}</p>{action}</div>}
function Alert({message,kind='error'}){return message?<div className={'alert '+kind} role={kind==='error'?'alert':'status'}>{kind==='error'?<AlertCircle size={17}/>:<CheckCircle2 size={17}/>}<span>{message}</span></div>:null}
function Metric({label,value,icon:Icon,detail,index=0}){return <motion.article className="metric" initial={{opacity:0,y:12}} animate={{opacity:1,y:0}} transition={{delay:index*.055,duration:.3}}><div className="metric-top"><span>{label}</span><span className="metric-icon"><Icon size={18}/></span></div><strong>{value}</strong><small>{detail}</small></motion.article>}
function Panel({title,subtitle,children,extra,className=''}){return <section className={'panel '+className}><header><div><h2>{title}</h2>{subtitle&&<p>{subtitle}</p>}</div>{extra}</header>{children}</section>}
function Table({rows,actions,compact=false}){return rows.length?<div className="table-scroll"><table><thead><tr><th>Transaction</th><th>Category</th><th>Date</th><th className="amount-cell">Amount</th>{actions&&<th aria-label="Actions"/>}</tr></thead><tbody>{rows.map(e=>{const Icon=catIcons[e.category]||Ellipsis;return <tr key={e.id}><td><div className="transaction"><div className={'category-icon '+e.category}><Icon size={17}/></div><span>{e.description||e.category}</span></div></td><td><span className="category-label">{e.category}</span></td><td className="date-cell">{e.date}</td><td className="amount-cell">{money(e.amount)}</td>{actions&&<td><div className="row-actions"><button title="Edit amount" aria-label={'Edit '+(e.description||e.category)} onClick={()=>actions('edit',e)}><Pencil size={16}/></button><button className="delete-icon" title="Delete expense" aria-label={'Delete '+(e.description||e.category)} onClick={()=>actions('delete',e)}><Trash2 size={16}/></button></div></td>}</tr>})}</tbody></table></div>:<Empty/>}
function ChartTip({active,payload,label}){return active&&payload?.length?<div className="chart-tip"><span>{label||payload[0].name}</span><strong>{money(payload[0].value)}</strong></div>:null}
function Trend({monthly}){const rows=Object.entries(monthly).sort(([a],[b])=>a.localeCompare(b)).map(([m,v])=>({month:monthName(m),amount:Number(v)}));return rows.length?<div className="chart"><ResponsiveContainer width="100%" height="100%"><AreaChart data={rows} margin={{left:3,right:12,top:14,bottom:0}}><defs><linearGradient id="spendFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#1da384" stopOpacity=".34"/><stop offset="100%" stopColor="#1da384" stopOpacity=".015"/></linearGradient></defs><CartesianGrid vertical={false} stroke="var(--line)" strokeDasharray="4 5"/><XAxis dataKey="month" axisLine={false} tickLine={false} tick={{fill:'var(--muted)',fontSize:11}}/><YAxis width={62} axisLine={false} tickLine={false} tick={{fill:'var(--muted)',fontSize:11}} tickFormatter={v=>'₹'+Intl.NumberFormat('en-IN',{notation:'compact'}).format(v)}/><Tooltip content={<ChartTip/>}/><Area type="monotone" dataKey="amount" stroke="#159779" strokeWidth={2.5} fill="url(#spendFill)" dot={{r:3,fill:"#159779",stroke:"var(--surface)",strokeWidth:1.5}} activeDot={{r:6}} animationDuration={650}/></AreaChart></ResponsiveContainer></div>:<Empty text="Add expenses to see your spending trend."/>}
function Breakdown({category}){const data=Object.entries(category).sort((a,b)=>Number(b[1])-Number(a[1]));const rows=data.map(([name,value],i)=>({name,value:Number(value),color:palette[i%palette.length]}));const total=rows.reduce((a,b)=>a+b.value,0);return total>0?<><div className="donut-wrap"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={rows} dataKey="value" nameKey="name" innerRadius="69%" outerRadius="90%" paddingAngle={2} stroke="none" animationDuration={650}>{rows.map(v=><Cell key={v.name} fill={v.color}/>)}</Pie><Tooltip content={<ChartTip/>}/></PieChart></ResponsiveContainer><div className="donut-center"><small>Total spent</small><strong>{money(total)}</strong></div></div><div className="legend">{rows.map(v=><div key={v.name}><span className="dot" style={{background:v.color}}/><span className="capitalize">{v.name}</span><b>{(v.value/total*100).toFixed(1)}%</b></div>)}</div></>:<Empty text="No spending categories yet."/>}
function BudgetSummary({budget,spent}){const limit=Number(budget||0),used=Number(spent||0),pct=limit?used/limit*100:0;return limit?<><div className="budget-hero"><div><span>Spent this month</span><h3>{money(used)}</h3><small>of {money(limit)} budget</small></div><div className={'percent '+(pct>=100?'over':'')}>{pct.toFixed(1)}%</div></div><div className="progress" role="progressbar" aria-label="Budget utilization" aria-valuenow={Math.min(pct,100)} aria-valuemin={0} aria-valuemax={100}><motion.div initial={{width:0}} animate={{width:Math.min(pct,100)+'%'}} style={{background:pct>=100?'#df716b':pct>=80?'#e5a83d':''}}/></div><div className="budget-foot"><span>{pct>=100?'Budget limit reached':pct>=80?'Approaching limit':'Within your budget'}</span><b>{money(limit-used)} remaining</b></div></>:<Empty text="No budget has been set for this month."/>}
function Dashboard({data,go,open}){
 const s=data.stats,month=localDate().slice(0,7);
 const [period,setPeriod]=useState('all'),[filter,setFilter]=useState(''),[tablePage,setTablePage]=useState(1);
 const months=Object.keys(data.monthly).sort();
 const selected=period==='all'?months:period==='3'?months.slice(-3):months.slice(-6);
 const trend=Object.fromEntries(selected.map(m=>[m,data.monthly[m]]));
 const category=period==='all'?data.category:data.expenses.filter(e=>selected.includes(monthOf(e.date))).reduce((o,e)=>{o[e.category]=(o[e.category]||0)+cents(e.amount);return o},{});
 const scopedCategories=period==='all'?category:Object.fromEntries(Object.entries(category).map(([k,v])=>[k,v/100]));
 const recent=filteredExpenses(data.expenses,{search:filter,category:'',start:'',end:'',min:'',max:''});
 const pages=Math.max(1,Math.ceil(recent.length/5)),currentPage=Math.min(tablePage,pages),rows=recent.slice((currentPage-1)*5,currentPage*5);
 const topCategories=Object.entries(data.category).sort((a,b)=>Number(b[1])-Number(a[1])).slice(0,3);
 return <>
 <div className="metrics overview-metrics">
 <Metric label="Total spending" value={money(s.total_spending)} icon={Wallet} detail="All recorded expenses"/>
 <Metric label="Transactions" value={s.total_transactions} icon={ReceiptText} detail="Total expense records" index={1}/>
 <Metric label="Average expense" value={money(s.average_expense)} icon={TrendingUp} detail="Per transaction" index={2}/>
 <Metric label="Highest expense" value={money(s.highest_expense)} icon={ArrowUpRight} detail="Largest single payment" index={3}/>
 <Metric label="This month" value={money(data.monthly[month])} icon={CalendarDays} detail={monthName(month)} index={4}/>
 </div>
 <div className="overview-layout">
 <div className="overview-primary">
 <div className="overview-charts">
 <Panel title="Spending trend" subtitle="Monthly expense history" extra={<select className="compact-select" aria-label="Chart date range" value={period} onChange={e=>setPeriod(e.target.value)}><option value="all">All months</option><option value="3">Last 3 recorded months</option><option value="6">Last 6 recorded months</option></select>}><Trend monthly={trend}/></Panel>
 <Panel title="Spending breakdown" subtitle={period==='all'?'All categories':'Selected months'}><Breakdown category={scopedCategories}/></Panel>
 </div>
 <Panel title="Recent transactions" subtitle="Review and manage your expense records" className="overview-table" extra={<button className="text-button" onClick={()=>go('Transactions')}>View all <ArrowRight size={15}/></button>}>
 <div className="table-tools"><label className="search-input"><Search size={16}/><input aria-label="Filter recent transactions" placeholder="Search transactions" value={filter} onChange={e=>{setFilter(e.target.value);setTablePage(1)}}/></label><Button variant="secondary" icon={Download} onClick={()=>exportCSV(recent)} disabled={!recent.length}>Export</Button></div>
 <Table rows={rows} actions={open}/>
 {!data.expenses.length&&<Button onClick={()=>open('add')} icon={Plus}>Add first expense</Button>}
 <div className="table-footer"><span>{recent.length?((currentPage-1)*5+1)+'–'+Math.min(currentPage*5,recent.length):'0'} of {recent.length} transactions</span><div className="pagination"><button className="icon-button" aria-label="Previous transaction page" disabled={currentPage===1} onClick={()=>setTablePage(currentPage-1)}><ChevronLeft size={16}/></button><span>{currentPage} / {pages}</span><button className="icon-button" aria-label="Next transaction page" disabled={currentPage===pages} onClick={()=>setTablePage(currentPage+1)}><ChevronRight size={16}/></button></div></div>
 </Panel>
 </div>
 <aside className="overview-rail">
 <Panel title="Monthly budget" subtitle={monthName(month)} extra={<button className="text-button" onClick={()=>go('Budgets')}>Manage <ArrowRight size={14}/></button>}><BudgetSummary budget={data.budgets[month]} spent={data.monthly[month]}/></Panel>
 <Panel title="Top categories" subtitle="All-time spending"><div className="category-rank">{topCategories.map(([name,value],i)=>{const Icon=catIcons[name]||Ellipsis;const share=Number(s.total_spending)>0?Number(value)/Number(s.total_spending)*100:0;return <div className="rank-item" key={name}><div className="rank-heading"><div className={'category-icon '+name}><Icon size={17}/></div><div><b className="capitalize">{name}</b><small>{money(value)}</small></div><strong>{share.toFixed(1)}%</strong></div><div className="rank-progress"><motion.div initial={{width:0}} animate={{width:share+'%'}} style={{background:palette[i]}}/></div></div>})}{!topCategories.length&&<Empty text="No spending data yet."/>}</div><button className="rail-link" onClick={()=>go('Analytics')}>Explore analytics <ArrowRight size={15}/></button></Panel>
 <Panel title="Quick actions" className="quick-actions"><button onClick={()=>open('add')}><span><Plus size={18}/></span>Add an expense<ArrowRight size={15}/></button><button onClick={()=>go('Budgets')}><span><Wallet size={18}/></span>Set a budget<ArrowRight size={15}/></button><button onClick={()=>go('Transactions')}><span><ReceiptText size={18}/></span>Expense history<ArrowRight size={15}/></button></Panel>
 </aside>
 </div></>}
function Transactions({data,open,initialSearch=''}){const [f,setF]=useState({search:initialSearch,category:'',start:'',end:'',min:'',max:''});const update=(key,value)=>setF(o=>({...o,[key]:value}));const invalidRange=f.min!==''&&f.max!==''&&Number(f.min)>Number(f.max)||f.start&&f.end&&f.start>f.end;const rows=useMemo(()=>invalidRange?[]:filteredExpenses(data.expenses,f),[data.expenses,f,invalidRange]);const cats=[...new Set(data.expenses.map(e=>e.category))].sort();return <><div className="metrics two"><Metric icon={ReceiptText} label="Matching transactions" value={rows.length} detail={'Of '+data.expenses.length+' records'}/><Metric icon={Wallet} label="Filtered spending" value={money(rows.reduce((n,e)=>n+cents(e.amount),0)/100)} detail="Current filtered view" index={1}/></div><Panel title="Expense history" subtitle="Search and filter transactions" extra={<Button variant="secondary" icon={Download} onClick={()=>exportCSV(rows)} disabled={!rows.length}>Export CSV</Button>}><div className="filters"><label className="search-input"><Search size={17}/><input aria-label="Search expenses" placeholder="Search expenses..." value={f.search} onChange={e=>update('search',e.target.value)}/></label><label>Category<select value={f.category} onChange={e=>update('category',e.target.value)}><option value="">All categories</option>{cats.map(c=><option key={c}>{c}</option>)}</select></label><label>From<input type="date" value={f.start} onChange={e=>update('start',e.target.value)}/></label><label>To<input type="date" value={f.end} onChange={e=>update('end',e.target.value)}/></label><label>Min amount<input type="number" min="0" step=".01" placeholder="₹0" value={f.min} onChange={e=>update('min',e.target.value)}/></label><label>Max amount<input type="number" min="0" step=".01" placeholder="Any" value={f.max} onChange={e=>update('max',e.target.value)}/></label></div>{invalidRange?<Alert message="Check the selected date or amount range."/>:<Table rows={rows} actions={open}/>}<div className="table-footer">{rows.length} matching expenses <button className="text-button" onClick={()=>setF({search:'',category:'',start:'',end:'',min:'',max:''})}>Clear filters</button></div></Panel></>}
function BudgetDeleteDialog({item,close,mutate}){
 const ref=useRef(null);
 const [busy,setBusy]=useState(false),[error,setError]=useState('');
 useEffect(()=>{const dialog=ref.current;dialog.showModal();return ()=>dialog.close()},[]);
 async function submit(e){
  e.preventDefault();setBusy(true);setError('');
  try{await mutate('deleteBudget',{month:item.month});close()}
  catch(e){setError(e.message)}finally{setBusy(false)}
 }
 return <dialog ref={ref} className="dialog" aria-labelledby="budget-delete-title" onCancel={e=>{e.preventDefault();if(!busy)close()}}>
  <motion.div initial={{opacity:0,y:12}} animate={{opacity:1,y:0}} className="dialog-body">
   <header><div><h2 id="budget-delete-title">Delete budget</h2><p>Remove this monthly spending limit? Your recorded expenses will not be deleted.</p></div><button type="button" className="icon-button" aria-label="Close dialog" onClick={close} disabled={busy}><X size={20}/></button></header>
   <form className="fields" onSubmit={submit}>
    <div className="selected-expense"><b>{monthName(item.month)}</b><span>{money(item.amount)}</span></div>
    <Alert message={error}/>
    <div className="dialog-actions"><Button type="button" variant="secondary" onClick={close} disabled={busy}>Cancel</Button><Button type="submit" variant="danger" disabled={busy} icon={busy?LoaderCircle:Trash2}>{busy?'Deleting…':'Delete budget'}</Button></div>
   </form>
  </motion.div>
 </dialog>
}
function Budgets({data,mutate}){
 const [month,setMonth]=useState(localDate().slice(0,7)),[amount,setAmount]=useState(''),[busy,setBusy]=useState(false),[error,setError]=useState(''),[pendingDelete,setPendingDelete]=useState(null);
 async function save(e){
  e.preventDefault();setBusy(true);setError('');
  try{await mutate('budget',{month,amount:asAmount(amount)});setAmount('')}
  catch(e){setError(e.message)}finally{setBusy(false)}
 }
 return <div className="dashboard-grid budget-grid">
  <Panel title="Set a monthly budget" subtitle="Choose a month and spending limit">
   <form className="fields" onSubmit={save}>
    <label>Budget month<input type="month" min="1000-01" max="9999-12" required value={month} onChange={e=>{setMonth(e.target.value);setAmount('')}}/></label>
    <label>Amount (₹)<input inputMode="decimal" placeholder={data.budgets[month]||'22000.00'} required value={amount} onChange={e=>setAmount(e.target.value)}/></label>
    <Alert message={error}/><Button disabled={busy} icon={busy?LoaderCircle:Wallet}>{busy?'Saving…':'Save budget'}</Button>
   </form>
  </Panel>
  <Panel title="Budget report" subtitle={monthName(month)}>
   <BudgetSummary budget={data.budgets[month]} spent={data.monthly[month]}/>
   <div className="budget-mini"><div><small>Budget</small><b>{money(data.budgets[month])}</b></div><div><small>Spent</small><b>{money(data.monthly[month])}</b></div></div>
  </Panel>
  <Panel title="Budget history" subtitle="Previously configured monthly limits" className="full">
   <div className="history">{Object.entries(data.budgets).sort(([a],[b])=>b.localeCompare(a)).map(([m,v])=>
    <div className="budget-history-item" key={m}>
     <button type="button" className="history-row" onClick={()=>{setMonth(m);setAmount('')}}><div><CalendarDays size={19}/><b>{monthName(m)}</b></div><span>{money(v)}</span><ArrowRight size={16}/></button>
     <button type="button" className="budget-delete-button" aria-label={'Delete budget for '+monthName(m)} title={'Delete budget for '+monthName(m)} disabled={busy} onClick={()=>setPendingDelete({month:m,amount:v})}><Trash2 size={17}/></button>
    </div>
   )}{!Object.keys(data.budgets).length&&<Empty text="No budget history yet."/>}</div>
  </Panel>
  {pendingDelete&&<BudgetDeleteDialog item={pendingDelete} mutate={mutate} close={()=>setPendingDelete(null)}/>}
 </div>
}
function Analytics({data}){const s=data.stats,rows=data.growth.filter(r=>r.growth!==null).map(r=>({month:monthName(r.current_month),growth:Number(r.growth)}));return <><div className="metrics three"><Metric label="Median expense" value={money(data.median)} icon={Wallet} detail="Middle transaction amount"/><Metric label="Lowest expense" value={money(s.lowest_expense)} icon={ArrowDownRight} detail="Smallest single payment" index={1}/><Metric label="Spending range" value={money(s.spending_range)} icon={Layers} detail="Highest minus lowest" index={2}/></div><Panel title="Month-over-month growth" subtitle="Change in spending versus the previous calendar month">{rows.length?<div className="chart tall"><ResponsiveContainer width="100%" height="100%"><BarChart data={rows}><CartesianGrid vertical={false} stroke="var(--line)" strokeDasharray="3 5"/><XAxis dataKey="month" tick={{fill:'var(--muted)'}}/><YAxis tickFormatter={n=>n+'%'} tick={{fill:'var(--muted)'}}/><Tooltip formatter={v=>Number(v).toFixed(2)+'%'} contentStyle={{background:'var(--surface)',color:'var(--text)',border:'1px solid var(--line)'}}/><Bar dataKey="growth" name="Growth" radius={[5,5,5,5]}>{rows.map(r=><Cell key={r.month} fill={r.growth>=0?'#d8a64e':'#159779'}/>)}</Bar></BarChart></ResponsiveContainer></div>:<Empty text="At least two consecutive months of spending are needed."/>}<div className="table-scroll"><table><thead><tr><th>Previous month</th><th>Current month</th><th>Previous spending</th><th>Current spending</th><th>Growth</th></tr></thead><tbody>{data.growth.map(r=><tr key={r.current_month}><td>{monthName(r.previous_month)}</td><td>{monthName(r.current_month)}</td><td>{money(r.previous_spending)}</td><td>{money(r.current_spending)}</td><td>{r.growth===null?'—':Number(r.growth).toFixed(2)+'%'}</td></tr>)}</tbody></table></div></Panel><div className="dashboard-grid"><Panel title="Monthly expense history"><Trend monthly={data.monthly}/></Panel><Panel title="Category distribution"><Breakdown category={data.category}/></Panel></div></>}
function ExpenseDialog({dialog,close,mutate,categories}) {
 const {kind,expense}=dialog;const ref=useRef(null);
 const [form,setForm]=useState({date:localDate(),category:'',description:'',amount:expense?String(expense.amount):'',allow_duplicate:false});
 const [busy,setBusy]=useState(false),[error,setError]=useState(''),[confirm,setConfirm]=useState(false);
 useEffect(()=>{ref.current?.showModal();},[]);
 const change=(k,v)=>setForm(p=>({...p,[k]:v}));
 async function submit(e){e.preventDefault();setError('');setBusy(true);try{
  if(kind==='add')await mutate('add',validateExpense(form));
  if(kind==='edit')await mutate('edit',{id:expense.id,amount:asAmount(form.amount)});
  if(kind==='delete'){if(!confirm)throw new Error('Confirm deletion first.');await mutate('delete',{id:expense.id});}
  close();
 }catch(e){setError(e.message)}finally{setBusy(false)}}
 return <dialog ref={ref} className="dialog" onCancel={e=>{e.preventDefault();if(!busy)close()}}><motion.div initial={{opacity:0,y:12}} animate={{opacity:1,y:0}} className="dialog-body"><header><div><h2>{kind==='add'?'Add expense':kind==='edit'?'Edit expense amount':'Delete expense'}</h2><p>{kind==='add'?'Record a new transaction.':kind==='edit'?'Update the amount for this transaction.':'This action cannot be undone.'}</p></div><button className="icon-button" aria-label="Close dialog" onClick={close} disabled={busy}><X size={20}/></button></header><form className="fields" onSubmit={submit}>
 {kind==='add'&&<><label>Expense date<DatePicker
    selected={form.date ? new Date(form.date + 'T12:00:00') : null}
    onChange={date => change('date', date ? localDate(date) : '')}
    dateFormat="dd-MM-yyyy"
    placeholderText="DD-MM-YYYY"
    minDate={new Date(1000, 0, 1)}
    maxDate={new Date(9999, 11, 31)}
    strictParsing
    required
/></label><label>Category<input required list="categories" maxLength={100} placeholder="e.g. Food" value={form.category} onChange={e=>change('category',e.target.value)}/><datalist id="categories">{categories.map(c=><option key={c} value={c}/>)}</datalist></label><label>Description<textarea maxLength={255} rows="3" placeholder="What did you spend on?" value={form.description} onChange={e=>change('description',e.target.value)}/></label></>}
 {expense&&<div className="selected-expense"><b>{expense.description||expense.category}</b><span>{expense.date} · {money(expense.amount)}</span></div>}
 {kind!=='delete'&&<label>Amount (₹)<input inputMode="decimal" placeholder="0.00" required value={form.amount} onChange={e=>change('amount',e.target.value)}/></label>}
 {kind==='add'&&<label className="checkbox"><input type="checkbox" checked={form.allow_duplicate} onChange={e=>change('allow_duplicate',e.target.checked)}/> Allow saving a possible duplicate</label>}
 {kind==='delete'&&<label className="checkbox"><input type="checkbox" checked={confirm} onChange={e=>setConfirm(e.target.checked)}/> I confirm that I want to delete this expense.</label>}
 <Alert message={error}/><div className="dialog-actions"><Button type="button" variant="secondary" onClick={close} disabled={busy}>Cancel</Button><Button type="submit" variant={kind==='delete'?'danger':'primary'} disabled={busy||(kind==='delete'&&!confirm)} icon={busy?LoaderCircle:kind==='delete'?Trash2:CheckCircle2}>{busy?'Working…':kind==='delete'?'Delete expense':kind==='edit'?'Save changes':'Save expense'}</Button></div></form></motion.div></dialog>
}
function PasswordField({id,label,visible,onToggle,...props}){
 const Icon=visible?EyeOff:Eye;
 return <div className="password-field"><label htmlFor={id}>{label}</label><div className="password-control"><input {...props} id={id} type={visible?'text':'password'}/><button type="button" className="password-toggle" aria-label={(visible?'Hide ':'Show ')+label.toLowerCase()} title={(visible?'Hide ':'Show ')+label.toLowerCase()} aria-controls={id} onClick={onToggle}><Icon size={19} aria-hidden="true"/></button></div></div>
}
function Auth({back,onLogin}) {
 const [showPassword,setShowPassword]=useState(false),[showConfirm,setShowConfirm]=useState(false);
 const [register,setRegister]=useState(false),[email,setEmail]=useState(''),[password,setPassword]=useState(''),[confirm,setConfirm]=useState(''),[otp,setOtp]=useState(''),[sentEmail,setSentEmail]=useState(''),[busy,setBusy]=useState(false),[error,setError]=useState(''),[notice,setNotice]=useState('');
 function switchMode(value){setShowPassword(false);setShowConfirm(false);setRegister(value);setError('');setNotice('');setPassword('');setConfirm('');setOtp('');setSentEmail('');}
 async function sendCode(){setBusy(true);setError('');setNotice('');try{const address=email.trim();const result=await request('/auth/send-code',{method:'POST',body:{email:address}});setSentEmail(address);setNotice(result.message);}catch(e){setError(e.message)}finally{setBusy(false)}}
 async function submit(e){e.preventDefault();setShowPassword(false);setShowConfirm(false);setBusy(true);setError('');setNotice('');try{
  if(register){if(!sentEmail||email.trim()!==sentEmail)throw new Error('Request a code for this email first.');if(password.length<10)throw new Error('Use at least 10 characters.');if(password!==confirm)throw new Error('Passwords do not match.');if(!/^\d{6}$/.test(otp))throw new Error('Enter the six-digit code.');await request('/auth/register',{method:'POST',body:{email:sentEmail,password,otp}});switchMode(false);setNotice('Account created. Sign in using your new password.');}
  else {const result=await request('/auth/login',{method:'POST',body:{email:email.trim(),password}});onLogin(result);}
 }catch(e){setError(e.message)}finally{setBusy(false)}}
 return <div className="auth-layout"><div className="auth-art"><Brand/><div className="auth-message"><span className="eyebrow">PERSONAL WORKSPACE</span><h1>Make room for what matters.</h1><p>Track every expense, understand your habits and stay on top of your budget.</p><div className="auth-pills"><span><ShieldCheck size={17}/> Account authentication</span><span><Lock size={17}/> Private workspace</span></div></div><div className="orb one"/><div className="orb two"/><div className="auth-bottom">FinTrack · Personal finance</div></div><main className="auth-main"><button className="text-button" onClick={back} disabled={busy}><ArrowLeft size={17}/> Back to home</button><motion.section initial={{opacity:0,y:15}} animate={{opacity:1,y:0}} className="auth-card"><h1>{register?'Create your account':'Welcome back'}</h1><p>{register?'Verify your email to create your workspace.':'Sign in to your existing FinTrack account.'}</p><div className="tabs"><button disabled={busy} className={!register?'active':''} onClick={()=>switchMode(false)}>Sign in</button><button disabled={busy} className={register?'active':''} onClick={()=>switchMode(true)}>Create account</button></div><form className="fields" onSubmit={submit}><label>Email address<input type="email" autoComplete="email" required maxLength={254} placeholder="you@example.com" value={email} disabled={busy} onChange={e=>{setEmail(e.target.value);setSentEmail('');setOtp('');}}/></label>{register&&<Button type="button" variant="secondary" disabled={busy||!/^\S+@\S+\.\S+$/.test(email.trim())} onClick={sendCode} icon={busy?LoaderCircle:ArrowRight}>{sentEmail?'Resend verification code':'Send verification code'}</Button>}{register&&sentEmail&&<label>Verification code<input inputMode="numeric" autoComplete="one-time-code" maxLength={6} required value={otp} onChange={e=>setOtp(e.target.value)} placeholder="6-digit code"/></label>}<PasswordField id="auth-password" label="Password" visible={showPassword} onToggle={()=>setShowPassword(v=>!v)} required autoComplete={register?'new-password':'current-password'} minLength={register?10:1} maxLength={128} value={password} onChange={e=>setPassword(e.target.value)} placeholder={register?'At least 10 characters':'Your password'}/>{register&&<PasswordField id="auth-confirm-password" label="Confirm password" visible={showConfirm} onToggle={()=>setShowConfirm(v=>!v)} required autoComplete="new-password" value={confirm} onChange={e=>setConfirm(e.target.value)} maxLength={128}/>} <Alert message={error}/><Alert message={notice} kind="success"/><Button disabled={busy||(register&&!sentEmail)} icon={busy?LoaderCircle:ArrowRight}>{busy?'Please wait…':register?'Create account':'Sign in'}</Button></form></motion.section></main></div>
}
function Home({demo,auth,theme,toggle}){
 const preview=[{name:'Sep',amount:17112},{name:'Oct',amount:19344},{name:'Nov',amount:20832},{name:'Dec',amount:18600}];
 return <div className="landing"><header className="landing-header"><Brand/><div><button className="icon-button" aria-label="Toggle color theme" onClick={toggle}>{theme==='dark'?<Sun/>:<Moon/>}</button><Button variant="secondary" onClick={auth}>Sign in</Button></div></header><main className="landing-hero"><motion.div className="intro" initial={{opacity:0,y:18}} animate={{opacity:1,y:0}}><span className="eyebrow"><span className="status-dot"/> PERSONAL FINANCE</span><h1>Spend with clarity.<br/><span>Live with confidence.</span></h1><p>FinTrack brings your daily expenses, monthly budgets and spending insights together in one personal workspace.</p><div className="hero-actions"><Button icon={ArrowRight} onClick={demo}>Explore demo</Button><Button variant="secondary" icon={ShieldCheck} onClick={auth}>Personal workspace</Button></div><small>Explore fictional sample data without creating an account.</small></motion.div><motion.div className="preview-shell" initial={{opacity:0,x:20}} animate={{opacity:1,x:0}} transition={{delay:.12}}><div className="preview-top"><Brand/><span className="pill">Sample dashboard</span></div><div className="mini-title">Financial overview</div><div className="mini-metrics"><div><span>Total spending</span><b>₹75,890.04</b></div><div><span>Transactions</span><b>32</b></div></div><div className="mini-chart"><ResponsiveContainer width="100%" height="100%"><AreaChart data={preview}><defs><linearGradient id="miniFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#51c3a2" stopOpacity=".45"/><stop offset="100%" stopColor="#51c3a2" stopOpacity="0"/></linearGradient></defs><XAxis dataKey="name" axisLine={false} tickLine={false} tick={{fill:'#a9c5bf'}}/><Area type="monotone" dataKey="amount" stroke="#8be2b2" strokeWidth={3} fill="url(#miniFill)"/></AreaChart></ResponsiveContainer></div><div className="mini-budget"><Wallet size={20}/><div><b>Monthly budget</b><span>Sample spending progress</span></div><strong>84.5%</strong></div></motion.div></main><div className="landing-features">{[[ReceiptText,'Track daily expenses','Add, edit, search and export your transactions.'],[Wallet,'Plan monthly budgets','Set a spending limit and see what remains.'],[ChartNoAxesCombined,'See the bigger picture','Explore categories, trends and monthly growth.']].map(([Icon,title,copy])=><div key={title}><Icon size={23}/><h3>{title}</h3><p>{copy}</p></div>)}</div></div>
}
function App(){
 const [theme,setTheme]=useState('light'),[mode,setMode]=useState('home'),[page,setPage]=useState('Dashboard'),[session,setSession]=useState(null),[demo,setDemo]=useState(()=>demoSeed()),[data,setData]=useState(null),[loading,setLoading]=useState(false),[error,setError]=useState(''),[toast,setToast]=useState(''),[dialog,setDialog]=useState(null),[mobile,setMobile]=useState(false),[busy,setBusy]=useState(false),[globalSearch,setGlobalSearch]=useState('');
 const operation=useRef(0),sessionRef=useRef(null),workspaceRef=useRef(null),demoRef=useRef(demo);
 const actual=mode==='demo'?calculateDemo(demo):data;
 useEffect(()=>{document.documentElement.dataset.theme=theme},[theme]);
 useEffect(()=>{if(!toast)return;const timer=setTimeout(()=>setToast(''),4500);return()=>clearTimeout(timer)},[toast]);
 function resetWorkspace(next){operation.current++;sessionRef.current=null;workspaceRef.current=null;setSession(null);setData(null);setDialog(null);setError('');setLoading(false);setBusy(false);setToast('');setMobile(false);setGlobalSearch('');setPage('Dashboard');setMode(next)}
 function expire(){resetWorkspace('auth');setToast('Session expired. Please sign in again.')}
 async function refresh(token){const id=++operation.current;setLoading(true);setError('');try{const result=await loadWorkspace(token);if(id===operation.current){workspaceRef.current=result;setData(result)}}catch(e){if(id!==operation.current)return;if(e.status===401)expire();else setError(e.message)}finally{if(id===operation.current)setLoading(false)}}
 function login(result){const s={token:result.access_token,user:result.user};sessionRef.current=s;setSession(s);setPage('Dashboard');setMode('personal');setData(null);setError('');refresh(s.token)}
 async function logout(){if(!sessionRef.current){resetWorkspace('home');return}setBusy(true);try{await request('/auth/logout',{method:'POST',token:sessionRef.current.token});resetWorkspace('home')}catch(e){if(e.status===401)resetWorkspace('home');else{setToast('Logout failed: '+e.message);setBusy(false)}}}
 function demoStart(){const seed=demoSeed();demoRef.current=seed;setDemo(seed);resetWorkspace('demo')}
 function go(p){setGlobalSearch('');setPage(p);setMobile(false)}
 function open(kind,expense){setDialog({kind,expense})}
 async function mutate(kind,payload){
  if(mode==='demo'){
   let current=demoRef.current, next=current;
   if(kind==='add'){if(current.expenses.length>=500)throw new Error('Demo limit reached. Reset sample data.');if(!payload.allow_duplicate&&matchesDuplicate(current.expenses,payload))throw new Error('Possible duplicate expense. Enable duplicate saving to continue.');const {allow_duplicate,...item}=payload;next={...current,expenses:[...current.expenses,{...item,id:crypto.randomUUID()}]};}
   if(kind==='edit')next={...current,expenses:current.expenses.map(e=>e.id===payload.id?{...e,amount:payload.amount}:e)};
   if(kind==='delete')next={...current,expenses:current.expenses.filter(e=>e.id!==payload.id)};
   if(kind==='budget'){if(!Object.hasOwn(current.budgets,payload.month)&&Object.keys(current.budgets).length>=120)throw new Error('Demo budget limit reached.');next={...current,budgets:{...current.budgets,[payload.month]:payload.amount}};}
   if(kind==='deleteBudget'){if(!Object.hasOwn(current.budgets,payload.month))throw new Error('Budget not found.');const budgets={...current.budgets};delete budgets[payload.month];next={...current,budgets};}
   demoRef.current=next;setDemo(next);
  } else {
   const token=sessionRef.current?.token;if(!token)throw new Error('Sign in again.');
   try{
    if(kind==='add')await request('/expenses',{method:'POST',token,body:payload});
    if(kind==='edit')await request('/expenses/'+encodeURIComponent(payload.id)+'/amount',{method:'PUT',token,body:{amount:payload.amount}});
    if(kind==='delete')await request('/expenses/'+encodeURIComponent(payload.id),{method:'DELETE',token});
    if(kind==='budget')await request('/budgets/'+encodeURIComponent(payload.month),{method:'PUT',token,body:{amount:payload.amount}});
    if(kind==='deleteBudget')await request('/budgets/'+encodeURIComponent(payload.month),{method:'DELETE',token});
   }catch(e){if(e.status===401)expire();throw e}
   if(sessionRef.current?.token===token)await refresh(token);
  }
  setToast(kind==='add'?'Expense added successfully':kind==='edit'?'Expense updated':kind==='delete'?'Expense deleted':kind==='deleteBudget'?'Monthly budget deleted':'Monthly budget saved');
 }
 const toggle=()=>setTheme(t=>t==='dark'?'light':'dark');
 return <MotionConfig reducedMotion="user"><div className="app-root">
 {mode==='home'?<Home demo={demoStart} auth={()=>resetWorkspace('auth')} theme={theme} toggle={toggle}/>:mode==='auth'?<Auth back={()=>resetWorkspace('home')} onLogin={login}/>:<div className="workspace">
  {mobile&&<button className="mobile-scrim" aria-label="Close navigation" onClick={()=>setMobile(false)}/>}
  <aside className={'sidebar '+(mobile?'shown':'')}><Brand/><div className="workspace-tag"><span className="status-dot"/>{mode==='demo'?'Demo workspace':'Personal workspace'}</div><div className="nav-title">WORKSPACE</div><nav>{nav.map(([name,Icon])=><button key={name} className={page===name?'selected':''} aria-current={page===name?'page':undefined} onClick={()=>go(name)}><Icon size={19}/>{name}</button>)}</nav><div className="sidebar-bottom">{mode==='demo'?<><div className="demo-notice"><ShieldCheck size={20}/><b>Sample data</b><p>Changes are temporary and private to this browser session.</p><button onClick={()=>{const seed=demoSeed();demoRef.current=seed;setDemo(seed);setToast('Sample data reset')}}><RefreshCw size={15}/> Reset demo</button></div><button className="side-link" onClick={()=>resetWorkspace('home')}><ArrowLeft size={19}/> Back to home</button></>:<><div className="account"><div className="avatar">{session?.user?.email?.[0]?.toUpperCase()||'U'}</div><div><strong>My account</strong><span title={session?.user?.email}>{session?.user?.email}</span></div></div><button className="side-link" disabled={busy} onClick={logout}><LogOut size={18}/>{busy?'Signing out…':'Sign out'}</button></>}</div></aside>
  <div className="workspace-main"><header className="topbar"><div className="top-title"><button className="icon-button mobile-menu" aria-label="Open navigation" onClick={()=>setMobile(v=>!v)}><Menu/></button><div className="top-title-copy"><strong>{page==='Dashboard'?'Expense dashboard':page}</strong><span>{mode==='demo'?'Explore FinTrack with sample data':'Welcome back, '+(session?.user?.email?.split('@')[0]||'there')}</span></div></div><div className="top-actions"><form className="global-search" onSubmit={e=>{e.preventDefault();setPage('Transactions');setMobile(false)}}><Search size={17}/><input aria-label="Search workspace" placeholder="Search your expenses..." value={globalSearch} onChange={e=>setGlobalSearch(e.target.value)}/></form>{mode==='personal'&&<button className="icon-button" aria-label="Refresh data" disabled={loading} onClick={()=>refresh(session.token)}><RefreshCw size={18} className={loading?'spinning':''}/></button>}<button className="icon-button" aria-label="Toggle color theme" onClick={toggle}>{theme==='dark'?<Sun size={19}/>:<Moon size={19}/>}</button><Button icon={Plus} onClick={()=>open('add')} disabled={!actual||loading}>Add expense</Button>{mode==='personal'&&<div className="top-avatar" title={session?.user?.email}>{session?.user?.email?.[0]?.toUpperCase()||'U'}</div>}</div></header>
  <main className="main-content"><div className="page-heading"><div><h1>{page==='Dashboard'?'Financial overview':page}</h1><p>{descriptions[page]}</p></div><div className="date-pill"><CalendarDays size={16}/>{new Intl.DateTimeFormat('en-IN',{day:'numeric',month:'short',year:'numeric'}).format(new Date())}</div></div>
  {mode==='demo'&&<div className="demo-banner"><ShieldCheck size={16}/> Fictional sample records only. No personal data is stored.</div>}
  {error&&<div className="error-block"><Alert message={error}/>{mode==='personal'&&<Button variant="secondary" icon={RefreshCw} onClick={()=>refresh(session.token)} disabled={loading}>Retry refresh</Button>}</div>}
  {loading&&!actual?<div className="loading"><LoaderCircle className="spinning" size={30}/><h2>Loading your workspace</h2><p>Free hosting may take a moment to wake up.</p><div className="metrics">{[1,2,3,4].map(i=><div key={i} className="skeleton"/>)}</div></div>:actual?<AnimatePresence mode="wait"><motion.div key={page} initial={{opacity:0,y:8}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-4}} transition={{duration:.2}} className="page-body">{page==='Dashboard'?<Dashboard data={actual} go={go} open={open}/>:page==='Transactions'?<Transactions key={globalSearch} data={actual} open={open} initialSearch={globalSearch}/>:page==='Budgets'?<Budgets data={actual} mutate={mutate}/>:<Analytics data={actual}/>}</motion.div></AnimatePresence>:null}
  </main></div></div>}
 {dialog&&actual&&<ExpenseDialog key={dialog.kind+(dialog.expense?.id||'')} dialog={dialog} close={()=>setDialog(null)} mutate={mutate} categories={[...new Set([...Object.keys(catIcons),...actual.expenses.map(e=>e.category)])]}/>}
 <AnimatePresence>{toast&&<motion.div className="toast" role="status" initial={{opacity:0,y:20}} animate={{opacity:1,y:0}} exit={{opacity:0,y:15}}><span>{toast}</span><button aria-label="Dismiss notification" onClick={()=>setToast('')}><X size={17}/></button></motion.div>}</AnimatePresence>
 </div></MotionConfig>
}
createRoot(document.getElementById('root')).render(<App/>);
