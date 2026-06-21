import axios from 'axios';

const baseURL = "/api/";

function objectToQueryString(obj, parentKey = '') {
    const parts = [];
    for (let key in obj) {
        if (!Object.prototype.hasOwnProperty.call(obj, key)) continue;
        let value = obj[key];
        let newKey = parentKey ? `${parentKey}[${key}]` : key;
        if (typeof value === 'object' && value !== null) {
            parts.push(objectToQueryString(value, newKey));
        } else {
            parts.push(encodeURIComponent(newKey) + '=' + encodeURIComponent(value));
        }
    }
    return parts.join('&');
}

async function apiGet(url, data) {
    const realURL = data 
        ? `${baseURL}${url}?${objectToQueryString(data)}`
        : `${baseURL}${url}`;
    try {
        const response = await axios.get(realURL);
        return response.data;
    } catch (error) {
        throw new Error(`Error: ${error.response ? error.response.status : error.message}`);
    }
}

async function apiPost(url, data) {
    const realURL = `${baseURL}${url}`;
    try {
        const response = await axios.post(realURL, data, {
            headers: {
                'Content-Type': 'application/json'
            }
        });
        return response.data;
    } catch (error) {
        throw new Error(`Error: ${error.response ? error.response.status : error.message}`);
    }
}

async function recommendGet(count, last) {
    const data = last != null 
        ? { count: count, last: last } 
        : { count: count };
        
    return await apiGet("get_recommend/1", data);
}

async function commentData(postid, count, last) {
    const data = last != null 
        ? { postId: postid, count: count, last: last } 
        : { postId: postid, count: count };
        
    return await apiGet("get_comment_detail", data);
}

async function accountInfo() {
	return await apiGet("get_self_information");
}
async function setAccountInfo({ nickName = null, bio = null } = {}) {
	var newUserInfo = {};
	if (nickName) {
		newUserInfo.nickName = nickName;
	}
	if (bio) {
		newUserInfo.bio = bio;
	}
	return await apiPost("set_self_information", newUserInfo);
	
}

async function accountLogin(userName, password) {
	return await apiPost("login", {
		userName: userName,
		password: password
	});
}

async function accountRegister(userName, password, nickName, email) {
	return await apiPost("register", {
		userName: userName,
		password: password,
		nickName: nickName,
		email: email
	});
}

async function postDetail(postId) {
	return apiGet("get_post_detail", { postId : postId, warp : 0 });
}

async function postNew(title, content, images) {
	return await apiPost("add_post", {
		title: title,
		content: content,
		images: images
	});
}

async function uploadImage(file, onUploadProgress) {
    const formData = new FormData();
    formData.append('image', file);


        const response = await axios.post(`${baseURL}image_upload`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
            onUploadProgress
        });
        return response.data; 
    /*} catch (error) {
        console.error("[API] Upload failed:", error);
        return { status: -1, error: error.message };
    }*/
}

async function commentNew(postId, comment) {
	return await apiPost("add_comment", {
		postId: postId,
		comment: comment
	});
}
	
export default {
	accountInfo,
	setAccountInfo,
	accountLogin,
	postDetail,
	accountRegister,
	recommendGet,
	postNew,
	uploadImage,
	commentData,
	commentNew
};

