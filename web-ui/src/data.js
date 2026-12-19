export const money = value => new Intl.NumberFormat('en-IN', {style:'currency', currency:'INR', maximumFractionDigits:2}).format(Number(value ?? 0));
export const localDate = (d = new Date()) => [d.getFullYear(), String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
export const toISO = value => value.split('-').reverse().join('-');
export const monthOf = value => toISO(value).slice(0,7);
export const fromISO = toISO;
export const monthName = value => value ? new Intl.DateTimeFormat('en-IN',{month:'short',year:'numeric'}).format(new Date(value+'-01T12:00:00')) : '';
export const cents = value => Math.round(Number(value)*100);
export const asAmount = value => {
  const s=String(value).trim();
  if (!/^\d{1,10}(\.\d{1,2})?$/.test(s) || Number(s)<=0 || Number(s)>9999999999.99) throw new Error('Enter a positive amount with up to two decimal places.');
  return (cents(s)/100).toFixed(2);
};
export const palette=['#178b72','#75b9a1','#6c84db','#edb567','#ba85c7','#6d9cac','#e08378','#95a7ad'];
export function demoSeed(today=new Date()) {
  const rows=[[1,'housing','Monthly rent',10500],[3,'food','Groceries',2450.50],[5,'transport','Metro pass',900],[8,'utilities','Electricity and internet',1650],[12,'food','Dining out',780],[15,'shopping','Household essentials',1250],[19,'education','Learning materials',650],[23,'entertainment','Movie and snacks',420]];
  const expenses=[],budgets={};
  [-3,-2,-1,0].forEach((offset,i)=>{
    const d=new Date(today.getFullYear(),today.getMonth()+offset,1);
    const month=localDate(d).slice(0,7); budgets[month]='22000.00';
    const end=offset===0?today.getDate():new Date(d.getFullYear(),d.getMonth()+1,0).getDate();
    rows.forEach(([day,category,description,amount],j)=>expenses.push({id:'demo-'+i+'-'+j,date:fromISO(month+'-'+String(Math.min(day,end)).padStart(2,'0')),category,description,amount:(Math.round(cents(amount)*[92,104,112,100][i]/100)/100).toFixed(2)}));
  });
  return {expenses,budgets};
}
export function calculateDemo({expenses,budgets}) {
  const category={},monthly={};
  let total=0; const amounts=expenses.map(x=>cents(x.amount)).sort((a,b)=>a-b);
  for(const e of expenses){const c=cents(e.amount);total+=c;category[e.category]=(category[e.category]??0)+c;const m=monthOf(e.date);monthly[m]=(monthly[m]??0)+c;}
  const n=amounts.length, med=n?(amounts[Math.floor((n-1)/2)]+amounts[Math.floor(n/2)])/200:null;
  const months=Object.keys(monthly).sort();
  const growth=months.slice(1).map((m,i)=>{const p=months[i],next=new Date(p+'-01T12:00:00');next.setMonth(next.getMonth()+1);return {previous_month:p,current_month:m,previous_spending:monthly[p]/100,current_spending:monthly[m]/100,growth:localDate(next).slice(0,7)===m&&monthly[p]!==0?Math.round((monthly[m]-monthly[p])/monthly[p]*10000)/100:null};});
  const rupees=o=>Object.fromEntries(Object.entries(o).map(([k,v])=>[k,v/100]));
  return {expenses,budgets,category:rupees(category),monthly:rupees(monthly),median:med,growth,stats:{total_spending:total/100,total_transactions:n,average_expense:n?Math.round(total/n)/100:null,highest_expense:n?amounts[n-1]/100:null,lowest_expense:n?amounts[0]/100:null,spending_range:n?(amounts[n-1]-amounts[0])/100:null}};
}
export function validateExpense(form){
  const category=form.category.trim().toLowerCase(), description=form.description.trim();
  if(!/^\d{4}-\d{2}-\d{2}$/.test(form.date)||Number(form.date.slice(0,4))<1000) throw new Error('Choose a valid date.');
  if(!category||category.length>100)throw new Error('Category must contain 1–100 characters.');
  if(description.length>255)throw new Error('Description must contain at most 255 characters.');
  return {date:fromISO(form.date),category,description,amount:asAmount(form.amount),allow_duplicate:form.allow_duplicate};
}
export const matchesDuplicate=(rows,e)=>rows.some(x=>x.date===e.date&&x.category.trim().toLowerCase()===e.category&&x.description.trim().toLowerCase()===e.description.toLowerCase()&&cents(x.amount)===cents(e.amount));
export function filteredExpenses(expenses, filters){
  const q=filters.search.trim().toLowerCase();
  return expenses.filter(e=>(!q||[e.category,e.description].some(v=>v.toLowerCase().includes(q)))&&(!filters.category||e.category===filters.category)&&(!filters.start||toISO(e.date)>=filters.start)&&(!filters.end||toISO(e.date)<=filters.end)&&(!filters.min||Number(e.amount)>=Number(filters.min))&&(!filters.max||Number(e.amount)<=Number(filters.max))).sort((a,b)=>toISO(b.date).localeCompare(toISO(a.date)));
}
export function exportCSV(rows){
  const esc=v=>{let s=String(v??'');if(/^[\s]*[=+\-@]/.test(s)) s="'"+s;return '"'+s.replaceAll('"','""')+'"';};
  const csv=['id,date,category,description,amount',...rows.map(e=>[e.id,e.date,e.category,e.description,Number(e.amount).toFixed(2)].map(esc).join(','))].join('\r\n');
  const url=URL.createObjectURL(new Blob(['\uFEFF',csv],{type:'text/csv;charset=utf-8;'}));const a=document.createElement('a');a.href=url;a.download='fintrack-expenses.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
