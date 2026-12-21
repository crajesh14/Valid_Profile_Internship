"use strict";
const $ = s => document.querySelector(s);
const root = $('#root'), modal = $('#dialog'), notice = $('#notice');
const esc = x => String(x ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const paths = {
 home:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 profile:'M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M4 21v-2a8 6 0 0 1 16 0v2',
 users:'M14 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M2 20a8 6 0 0 1 16 0 M17 4q6 4 0 8 M19 15q3 1 3 5',
 roles:'M12 2 3 6v5q0 7 9 11 9-4 9-11V6z M8 12l3 3 5-6',
 exit:'M10 3H3v18h7 M9 12h13m-5-5 5 5-5 5',add:'M12 4v16M4 12h16',arrow:'M3 12h18m-7-7 7 7-7 7'
};
const icon = k=>`<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[k]}"/></svg>`;
const brand = `<div class="brand"><svg viewBox="0 0 40 40" aria-hidden="true"><path fill="#80e9d6" d="M1 7h10l10 20-5 10z"/><path fill="#74a7ff" d="M15 7h10l-5 10zM29 7h10L23 37l-5-9z"/></svg>Valid Profile</div>`;
const orbit = `<svg aria-hidden="true" class="orbit" viewBox="-260 -170 520 340"><g transform="rotate(-23)">${Array.from({length:24},(_,i)=>`<ellipse rx="${227-i*3}" ry="${68+i*2}" transform="rotate(${i*4})" stroke="${i%4?'#69ccc9':'#98bcff'}" stroke-opacity="${.35+i/64}" stroke-width=".95" fill="none"/>`).join('')}<circle cx="0" cy="-68" r="6" fill="#b4fff0"/><circle cx="-226" cy="4" r="5" fill="#88b8ff"/></g><circle r="48" fill="#112f55" stroke="#6ebacc"/><path d="M-20 0l14 14 26-30" stroke="#88f6dc" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>`;
let account, rights, list=[], roles=[], catalog=[], search='', offset=0, refreshTask, generation=0, timer;
const can = p=>rights.permissions.includes(p);
const titles = {home:'Overview',profile:'My profile',users:'Users',roles:'Roles & permissions'};
const label = p=>p.replaceAll('_',' ').replace(/^./,x=>x.toUpperCase());
const btn=(action,text,id='',cls='small')=>`<button type="button" class="${cls}" data-act="${action}" data-id="${id}">${text}</button>`;
const pills = a=>`<div class="tags">${a.map(p=>`<span>${esc(label(p))}</span>`).join('')||'<small>No permissions assigned</small>'}</div>`;
function message(text,bad=false){
 clearTimeout(timer);
 if(modal.open && bad){modal.querySelector('.error')?.remove();modal.insertAdjacentHTML('beforeend',`<div class="error" role="alert">${esc(text)}</div>`);return}
 notice.textContent=text; notice.className=bad?'bad':''; notice.hidden=false;
 timer=setTimeout(()=>notice.hidden=true,5000);
}
const fail=e=>message(e.message||'Request failed',true);
const token=()=>sessionStorage.getItem('access');
function clearSession(){
 sessionStorage.removeItem('access'); sessionStorage.removeItem('refresh');
 account=rights=null; list=[]; roles=[]; search='';offset=0;modal.close();go('login');
}
async function request(path,method='GET',data,secure=true,retry=true){
 const sent=token();
 const headers={'Content-Type':'application/json'};
 if(secure && sent) headers.Authorization='Bearer '+sent;
 let response;
 try{response=await fetch(path,{method,headers,body:data===undefined?undefined:JSON.stringify(data),cache:'no-store'})}
 catch{throw Error('Cannot reach the API. Check that the server is running.')}
 const result=await response.json().catch(()=>({}));
 if(response.ok)return result;
 if(secure && response.status===401){
  if(retry && result.detail==='Token expired'){
   if(sent===token()){
    if(!refreshTask)refreshTask=renew().finally(()=>refreshTask=null);
    await refreshTask;
   }
   return request(path,method,data,true,false);
  }
  if(sent===token())clearSession();
  throw Error('Your session changed. Sign in again.');
 }
 const d=result.detail;
 throw Error(Array.isArray(d)?d.map(x=>[x.field,x.message||x.msg].filter(Boolean).join(' — ')).join('. '):d||'Request failed ('+response.status+')');
}
async function renew(){
 const ref=sessionStorage.getItem('refresh');
 try{
  const pair=await request('/refresh','POST',{refresh_token:ref},false);
  if(ref!==sessionStorage.getItem('refresh'))throw Error('Session changed');
  sessionStorage.setItem('access',pair.access_token);
  message('Session renewed automatically');
 }catch(e){
  if(ref===sessionStorage.getItem('refresh'))clearSession();
  throw Error('Session renewal failed. Sign in again.');
 }
}
function go(page){if(location.hash==='#'+page)render();else location.hash=page}
function field(name,title,value='',type='text',attrs=''){
 return `<label>${title}<input required name="${name}" type="${type}" value="${esc(value)}" ${attrs}></label>`;
}
const email=v=>field('email','Email address',v,'email','maxlength="254" autocomplete="email"');
const password=(fresh=false)=>field('password',fresh?'Password (8+ characters)':'Password','','password',`maxlength="128" autocomplete="${fresh?'new':'current'}-password" ${fresh?'minlength="8"':''}`);
function details(v={}){return `<div class="pair">${field('first_name','First name',v.first_name,'text','maxlength="50"')}${field('last_name','Last name',v.last_name,'text','maxlength="50"')}</div>${email(v.email)}${field('phone_number','Phone number (10 digits)',v.phone_number,'tel','pattern="[0-9]{10}" maxlength="10"')}`}
function welcome(reg){
 root.innerHTML=`<div class="welcome"><div class="art">${brand}<section><h1>One workspace.<br><b>Clear access.</b></h1><p>Manage your profile, team members and permissions in one place.</p></section>${orbit}<footer>Valid Profile &nbsp; / &nbsp; Access management</footer></div>
 <div class="signin"><section><div class="over">Account access</div><h1>${reg?'Create account':'Welcome back'}</h1><p>${reg?'Register for a personal workspace account.':'Sign in to your Valid Profile workspace.'}</p>
 <form id="${reg?'register':'login'}">${reg?details():email('')}${password(reg)}<button class="primary">${reg?'Create account':'Sign in'} ${icon('arrow')}</button></form>
 <p class="switch">${reg?'Already registered? <a href="#login">Sign in</a>':'New to Valid Profile? <a href="#register">Create account</a>'}</p></section></div></div>`;
}
async function render(){
 const seq=++generation;
 modal.close();
 let page=location.hash.slice(1)||'home';
 if(!token()){welcome(page==='register');return}
 try{
  const r=await request('/me/permissions');
  if(seq!==generation)return;
  rights=r;
  const me=can('view_own_profile')?await request('/users/me'):null;
  if(seq!==generation)return;
  account=me;
  const menu=['home'];
  if(me||can('update_own_profile'))menu.push('profile');
  if(can('view_all_users')||can('create_user'))menu.push('users');
  if(r.role==='Admin'&&can('manage_roles'))menu.push('roles');
  if(!menu.includes(page)){
   if(['profile','users','roles'].includes(page))message('Your role cannot open this page.',true);
   page='home';history.replaceState(null,'','#home');
  }
  const name=me?me.first_name+' '+me.last_name:r.role;
  root.innerHTML=`<div class="shell"><aside>${brand}<nav>${menu.map(k=>`<a href="#${k}" class="${page===k?'on':''}">${icon(k)} ${titles[k]}</a>`).join('')}</nav><div class="bottom"><div class="identity"><span class="avatar">${esc(name.slice(0,1).toUpperCase())}</span><div><strong>${esc(name)}</strong><small>${esc(r.role)}</small></div></div>${btn('logout',icon('exit')+' Sign out','','exit')}</div></aside>
  <div class="workspace"><div class="over">Workspace &nbsp; / &nbsp; ${esc(r.role)}</div><div class="row heading"><h1>${titles[page]}</h1><div id="tools"></div></div><section id="content"></section></div></div>`;
  const content=$('#content');
  if(page==='home'){
   content.innerHTML=`<div class="banner"><div class="over">Signed in · ${esc(r.role)}</div><h2>Welcome${me?', '+esc(me.first_name):''}.</h2><p>${r.permissions.length} permissions are active for your role. Review your access below.</p>${orbit}</div>
   <div class="cards"><section class="card"><h2>Your permissions</h2>${pills(r.permissions)}</section><section class="card"><h2>Workspace shortcuts</h2>${menu.slice(1).map(k=>`<p><a href="#${k}">${titles[k]} →</a></p>`).join('')||'<p>Ask your administrator for access.</p>'}</section></div>`;
  }
  if(page==='profile'){
   content.innerHTML=`<section class="card profile"><div class="row"><h2>Personal details</h2><span class="pill">${esc(r.role)}</span></div><form id="profile">${details(me||{})}${can('update_own_profile')?'<button class="primary">Save changes</button>':'<small>Read-only profile</small>'}</form></section>`;
   if(!can('update_own_profile'))content.querySelectorAll('input').forEach(i=>i.readOnly=true);
  }
  if(page==='users')await showUsers(content);
  if(page==='roles')await showRoles(content);
 }catch(e){if(seq===generation && token())root.innerHTML=`<div class="card">Could not load this page. ${btn('retry','Retry')} ${btn('logout','Sign out')}</div>`;fail(e)}
}
async function showUsers(content){
 if(can('create_user'))$('#tools').innerHTML=btn('create',icon('add')+' Add user','','primary');
 if(!can('view_all_users')){content.innerHTML='<p>You can create accounts. Your role cannot list users.</p>';return}
 const rows=await request('/users?'+new URLSearchParams({search,limit:11,offset}));
 if(!content.isConnected)return;
 list=rows.slice(0,10);
 content.innerHTML=`<div class="card"><form id="search" class="search"><input name="query" type="search" maxlength="100" aria-label="Search users" placeholder="Search name or email" value="${esc(search)}"><button>Search</button>${search?btn('clear','Clear'):''}</form>
 <div class="scroll"><table><thead><tr><th>Name / Email</th><th>Role</th><th>Status</th><th>Actions</th></tr></thead><tbody>${list.map(u=>{
 const own=u.id===account?.id;
 const edit=!own&&(rights.role==='Admin'||u.role!=='Admin');
 return `<tr><td><strong>${esc(u.first_name)} ${esc(u.last_name)}</strong>${own?' (you)':''}<small>${esc(u.email)}</small></td><td>${esc(u.role)}</td><td><span class="pill ${u.status==='active'?'active':'inactive'}">${esc(u.status)}</span></td><td><div class="actions">${btn('view','View',u.id)}${edit&&can('update_any_user')?btn('edit','Edit',u.id):''}${edit&&rights.role==='Admin'?btn('assign','Role',u.id):''}${edit&&can('change_user_status')?btn('status',u.status==='active'?'Disable':'Enable',u.id):''}${edit&&can('delete_user')?btn('delete','Delete',u.id,'small danger'):''}</div></td></tr>`;
 }).join('')}</tbody></table></div>${list.length?'':'<p>No matching users.</p>'}<div class="row pager"><small>Page ${offset/10+1}</small><div class="actions">${offset?btn('prev','Previous'):''}${rows.length>10?btn('next','Next'):''}</div></div></div>`;
}
async function showRoles(content){
 $('#tools').innerHTML=btn('newRole',icon('add')+' Create role','','primary');
 roles=await request('/roles');catalog=await request('/permissions');
 if(!content.isConnected)return;
 content.innerHTML=`<div class="cards">${roles.map(r=>`<div class="card"><div class="row"><h2>${esc(r.name)}</h2><small>${r.protected?'Built-in':'Custom'}</small></div><p>${esc(r.description)}</p>${pills(r.permissions)}${r.protected?'':`<div class="actions">${btn('editRole','Edit permissions',r.id)}${btn('deleteRole','Delete',r.id,'small danger')}</div>`}</div>`).join('')}</div>`;
}
function show(title,html,action='',id=0,save='Save'){
 modal.innerHTML=`<h2>${esc(title)}</h2><form id="${action||'info'}" data-id="${id}">${html}<div class="actions">${btn('close',action?'Cancel':'Close')}${action?`<button class="primary">${save}</button>`:''}</div></form>`;
 modal.showModal();
}
function permissionBoxes(selected){
 return '<fieldset><legend>Permissions</legend>'+catalog.filter(p=>p.name!=='manage_roles').map(p=>`<label class="check"><input type="checkbox" name="permission" value="${esc(p.name)}" ${selected.includes(p.name)?'checked':''}>${esc(p.description||label(p.name))}</label>`).join('')+'</fieldset>';
}
async function logout(){
 const ref=sessionStorage.getItem('refresh');
 try{await request('/logout','POST',{refresh_token:ref},false);message('Signed out successfully')}
 catch{message('Signed out locally. Server revocation could not be confirmed.',true)}
 finally{clearSession()}
}
async function action(key,id){
 if(key==='logout')return logout();
 if(key==='retry')return render();
 if(key==='close')return modal.close();
 if(key==='create')return show('Add user',details()+password(true),'create',0,'Create user');
 if(key==='newRole')return show('Create role',field('name','Role name','','text','maxlength="50"')+'<label>Description<input name="description" maxlength="255"></label>'+permissionBoxes([]),'newRole',0,'Create role');
 const role=roles.find(r=>r.id===id);
 if(key==='editRole')return show('Edit '+role.name,permissionBoxes(role.permissions),'editRole',id);
 if(key==='deleteRole')return show('Delete '+role.name+'?','<p>This permanently removes the role. Reassign its users first.</p>','deleteRole',id,'Delete role');
 if(['next','prev','clear'].includes(key)){
  if(key==='clear'){search='';offset=0}else offset+=key==='next'?10:-10;
  return render()
 }
 const u=list.find(x=>x.id===id);
 if(key==='view'||key==='edit'){
  const fresh=await request('/users/'+id);
  if(key==='edit')return show('Edit user',details(fresh),'edit',id);
  return show(fresh.first_name+' '+fresh.last_name,`<p>${esc(fresh.email)}</p><p>${esc(fresh.phone_number)}</p><p>${esc(fresh.role)} · ${esc(fresh.status)}</p>`)
 }
 if(key==='assign'){
  roles=await request('/roles');
  return show('Assign role',`<p>${esc(u.email)} will need to sign in again if the role changes.</p><label>Role<select name="role_id">${roles.map(r=>`<option value="${r.id}" ${u.role_id===r.id?'selected':''}>${esc(r.name)}</option>`).join('')}</select></label>`,'assign',id,'Assign role');
 }
 if(key==='delete')return show('Delete account?',`<p>Permanently delete ${esc(u.email)} and its sessions?</p>`,'delete',id,'Delete user');
 if(key==='status'){
  const next=u.status==='active'?'inactive':'active';
  return show('Change account status',`<p>Set ${esc(u.email)} to ${next}?</p><input type="hidden" name="status" value="${next}">`,'status',id,'Confirm')
 }
}
async function submit(form){
 const fd=new FormData(form), data=Object.fromEntries(fd), key=form.id, id=Number(form.dataset.id);
 if(key==='register'){
  await request('/register','POST',data,false);go('login');message('Account created. Sign in with your new password.');return
 }
 if(key==='login'){
  const pair=await request('/login','POST',data,false);
  sessionStorage.setItem('access',pair.access_token);sessionStorage.setItem('refresh',pair.refresh_token);
  go('home');message('Signed in successfully');return
 }
 if(key==='search'){search=data.query.trim();offset=0;return render()}
 const selected={permissions:fd.getAll('permission')};
 const actions={
  profile:['/users/me','PUT',data,'Profile updated'],
  create:['/users','POST',data,'User created'],
  edit:['/users/'+id,'PUT',data,'User updated'],
  status:['/users/'+id+'/status','PATCH',data,'Account status updated'],
  delete:['/users/'+id,'DELETE',undefined,'User deleted'],
  assign:['/users/'+id+'/role','PUT',{role_id:Number(data.role_id)},'Role saved'],
  newRole:['/roles','POST',{name:data.name,description:data.description,...selected},'Role created'],
  editRole:['/roles/'+id+'/permissions','PUT',selected,'Permissions saved'],
  deleteRole:['/roles/'+id,'DELETE',undefined,'Role deleted']
 };
 if(!actions[key])return;
 const [path,method,body,msg]=actions[key];
 await request(path,method,body);
 if(key==='delete'&&list.length===1&&offset)offset-=10;
 if(key==='create'){search='';offset=0}
 modal.close();message(msg);await render();
}
document.addEventListener('submit',async e=>{
 e.preventDefault();const b=e.submitter;
 if(b)b.disabled=true;
 try{await submit(e.target)}catch(error){fail(error)}finally{if(b)b.disabled=false}
});
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-act]');
 if(b)action(b.dataset.act,Number(b.dataset.id)).catch(fail)
});
window.addEventListener('hashchange',render);
render();
