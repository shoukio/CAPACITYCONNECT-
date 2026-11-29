const sidebar=document.querySelector('#sidebar');
document.querySelector('#sidebarToggle')?.addEventListener('click',()=>sidebar.classList.toggle(window.innerWidth<900?'open':'collapsed'));
setTimeout(()=>document.querySelectorAll('.toast').forEach(toast=>toast.remove()),4000);

document.querySelectorAll('.sidebar nav a').forEach(link=>{
  if(link.pathname===window.location.pathname) link.classList.add('active');
});

const chatbot=document.querySelector('#chatbot');
if(chatbot){
  const launcher=document.querySelector('#chatLauncher');
  const panel=document.querySelector('#chatPanel');
  const close=document.querySelector('#chatClose');
  const form=document.querySelector('#chatForm');
  const input=document.querySelector('#chatInput');
  const messages=document.querySelector('#chatMessages');
  const suggestions=document.querySelector('#chatSuggestions');

  const openChat=()=>{
    panel.hidden=false;
    launcher.setAttribute('aria-expanded','true');
    input.focus();
  };
  const closeChat=()=>{
    panel.hidden=true;
    launcher.setAttribute('aria-expanded','false');
    launcher.focus();
  };
  const addMessage=(text,kind)=>{
    const bubble=document.createElement('div');
    bubble.className=`chat-message ${kind}-message`;
    bubble.textContent=text;
    messages.appendChild(bubble);
    messages.scrollTop=messages.scrollHeight;
    return bubble;
  };
  const askAssistant=async(message)=>{
    addMessage(message,'user');
    suggestions.hidden=true;
    input.value='';
    input.disabled=true;
    form.querySelector('button').disabled=true;
    const loading=addMessage('Finding a helpful answer…','bot');
    try{
      const response=await fetch('/chatbot/message/',{
        method:'POST',
        headers:{
          'Content-Type':'application/json',
          'X-CSRFToken':document.querySelector('meta[name="csrf-token"]').content
        },
        body:JSON.stringify({message})
      });
      const result=await response.json();
      loading.remove();
      if(!response.ok) throw new Error(result.error||'The assistant could not respond.');
      addMessage(result.reply,'bot');
      result.courses.forEach(course=>{
        const link=document.createElement('a');
        link.className='chat-course-link';
        link.href=course.url;
        const icon=document.createElement('i');
        icon.className='bi bi-journal-bookmark-fill';
        const details=document.createElement('span');
        const title=document.createElement('strong');
        const category=document.createElement('small');
        title.textContent=course.title;
        category.textContent=course.category;
        details.append(title,category);
        link.append(icon,details);
        messages.appendChild(link);
      });
      messages.scrollTop=messages.scrollHeight;
    }catch(error){
      loading.remove();
      addMessage(error.message||'Sorry, something went wrong. Please try again.','bot');
    }finally{
      input.disabled=false;
      form.querySelector('button').disabled=false;
      input.focus();
    }
  };

  launcher.addEventListener('click',()=>panel.hidden?openChat():closeChat());
  close.addEventListener('click',closeChat);
  form.addEventListener('submit',event=>{
    event.preventDefault();
    const message=input.value.trim();
    if(message) askAssistant(message);
  });
  suggestions.addEventListener('click',event=>{
    const button=event.target.closest('[data-prompt]');
    if(button) askAssistant(button.dataset.prompt);
  });
  document.addEventListener('keydown',event=>{
    if(event.key==='Escape'&&!panel.hidden) closeChat();
  });
}
