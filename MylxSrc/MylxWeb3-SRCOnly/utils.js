import { snackbar } from 'mdui/functions/snackbar.js';

function getQueryVariable(variable)
{
    var query = window.location.search.substring(1);
    var vars = query.split("&")
    for (var i=0;i<vars.length;i++) {
        var pair = vars[i].split("=")
        if(pair[0] == variable){return pair[1]}
    }
    return(null);
}

function getCookie(name) {
  const cookieArr = document.cookie.split(";")
  for (let i = 0; i < cookieArr.length; i++) {
    const cookiePair = cookieArr[i].trim()
    if (cookiePair.startsWith(name + "=")) {
      return cookiePair.substring(name.length + 1);
    }
  }
  return null;
}

function setCookie(name, value, days) {
  var expires = ""
  if (days) {
    var date = new Date()
    date.setTime(date.getTime() + (days * 24 * 60 * 60 * 1000));
    expires = "; expires=" + date.toUTCString()
  }
  document.cookie = name + "=" + value + expires + "; path=/";
}

function refreshPage() {
	window.location.href = window.location.pathname+window.location.search
} 

function getLoginRedirectUrl(){
	const target = encodeURIComponent(window.location.pathname+window.location.search);
	return `/login?redirect=${target}`
}

function loginStatus(){
	const token = getCookie("mylx1webtoken");
	console.log(token);
	if(token && token != "null"){
		return true;
	}
	return false;
}

export default { getQueryVariable, getCookie, setCookie, loginStatus, getLoginRedirectUrl, refreshPage, }
