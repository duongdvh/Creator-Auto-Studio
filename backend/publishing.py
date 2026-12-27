"""Approved OAuth access tokens only: YouTube private, Facebook Page, TikTok inbox.
No unattended public posting, no token rotation, no retries of ambiguous writes.
"""
import re
from .remote import call, data, bearer, upload_url, RemoteError

YT = "https://www.googleapis.com"
TIK = "https://open.tiktokapis.com/v2/post/publish"
FB = "https://graph.facebook.com/v27.0"
MAX_UPLOAD = 64_000_000  # one TikTok chunk per official transfer constraints


def identifier(value):
    if not isinstance(value,str) or not re.fullmatch(r"[A-Za-z0-9_~.-]{1,128}",value):
        raise RemoteError("Missing or invalid provider ID.")
    return value


def tiktok_data(response):
    obj=data(response)
    if obj.get("error",{}).get("code")!="ok" or not isinstance(obj.get("data"),dict):
        raise RemoteError("TikTok rejected the operation. Verify video.upload authorization and app approval.")
    return obj["data"]


def account(platform,token):
    headers=bearer(token)
    try:
        if platform=="youtube":
            item=data(call("GET",YT+"/youtube/v3/channels",headers=headers,params={"part":"snippet","mine":"true"}))["items"]
            if len(item)!=1:
                raise RemoteError("Choose exactly one authorized YouTube channel.")
            return {"id":identifier(item[0]["id"]),"name":str(item[0]["snippet"]["title"])[:200]}
        if platform=="facebook":
            item=data(call("GET",FB+"/me",headers=headers,params={"fields":"id,name,category"}))
            if not item.get("category"):
                raise RemoteError("Use a Facebook Page access token, not a personal token.")
            return {"id":identifier(str(item["id"])),"name":str(item["name"])[:200]}
        if platform=="tiktok":
            item=tiktok_data(call("GET","https://open.tiktokapis.com/v2/user/info/",headers=headers,params={"fields":"open_id,display_name"}))["user"]
            return {"id":identifier(item["open_id"]),"name":str(item["display_name"])[:200]}
    except (KeyError,TypeError,IndexError):
        raise RemoteError("Could not verify the authorized destination account.") from None
    raise ValueError("Unknown platform.")


def upload(platform, token, path, job, remember, made_for_kids=False):
    size=path.stat().st_size
    if not 1 <= size <= MAX_UPLOAD:
        raise ValueError("API uploads are limited to 64 MB; use Quick Kit for larger videos.")
    title=job["idea"].strip().replace("<","").replace(">","")[:100] or "Creator Auto Studio"
    description=(job["caption"]+"\n"+job["hashtags"]).strip().replace("<","").replace(">","")
    headers=bearer(token)
    if platform=="youtube":
        # https://developers.google.com/youtube/data/guides/using_resumable_upload_protocol
        r=call("POST",YT+"/upload/youtube/v3/videos",params={"uploadType":"resumable","part":"snippet,status"},
            headers={**headers,"X-Upload-Content-Length":str(size),"X-Upload-Content-Type":"video/mp4"},
            json={"snippet":{"title":title,"description":description[:5000],"categoryId":"22"},
                  "status":{"privacyStatus":"private","selfDeclaredMadeForKids":made_for_kids}},expected=(200,201))
        url=upload_url(r.headers.get("Location"),"www.googleapis.com")
        with path.open("rb") as stream:
            result=data(call("PUT",url,headers={**headers,"Content-Type":"video/mp4","Content-Length":str(size)},data=stream,expected=(200,201)))
        ref=identifier(result.get("id"))
        remember(ref)
        return "uploaded", "YouTube private video uploaded; review processing and publication in Studio."
    if platform=="facebook":
        # https://www.postman.com/meta/facebook/folder/s71i3e7/reels-publishing
        result=data(call("POST",FB+"/me/video_reels",headers=headers,data={"upload_phase":"start"}))
        ref=identifier(str(result.get("video_id","")))
        remember(ref)
        url=upload_url(result.get("upload_url"),"rupload.facebook.com")
        with path.open("rb") as stream:
            uploaded=data(call("POST",url,headers={"Authorization":"OAuth "+token,"offset":"0","file_size":str(size),"Content-Type":"application/octet-stream"},data=stream))
        if uploaded.get("success") is not True:
            raise RemoteError("Facebook did not acknowledge video transfer.")
        finished=data(call("POST",FB+"/me/video_reels",headers=headers,
            data={"upload_phase":"finish","video_id":ref,"video_state":"PUBLISHED","title":title,"description":description[:3000]}))
        if finished.get("success") is not True:
            raise RemoteError("Facebook did not acknowledge finish; reconcile in Page dashboard.")
        return "processing","Facebook Page Reel submitted; check status before assuming publication."
    if platform=="tiktok":
        # https://developers.tiktok.com/docs/en/content-posting-api-reference-upload-video
        result=tiktok_data(call("POST",TIK+"/inbox/video/init/",headers=headers,
            json={"source_info":{"source":"FILE_UPLOAD","video_size":size,"chunk_size":size,"total_chunk_count":1}}))
        ref=identifier(result.get("publish_id"))
        remember(ref)
        url=upload_url(result.get("upload_url"),"open-upload.tiktokapis.com")
        with path.open("rb") as stream:
            call("PUT",url,headers={"Content-Type":"video/mp4","Content-Length":str(size),"Content-Range":f"bytes 0-{size-1}/{size}"},data=stream,expected=(201,))
        return "processing","TikTok draft transferred; check status, then finish in TikTok inbox."
    raise ValueError("Unknown platform.")


def status(platform, token, ref):
    ref=identifier(ref)
    headers=bearer(token)
    if platform=="youtube":
        result=data(call("GET",YT+"/youtube/v3/videos",headers=headers,params={"part":"status","id":ref}))
        items=result.get("items",[])
        if not items:
            raise RemoteError("Video not accessible; verify the same account in YouTube Studio.")
        state=items[0].get("status",{})
        if state.get("uploadStatus") in ("failed","rejected","deleted"):
            return "failed","YouTube reports upload failure or rejection."
        return "uploaded","YouTube upload exists; inspect privacy and processing in Studio."
    if platform=="facebook":
        result=data(call("GET",FB+"/"+ref,headers=headers,params={"fields":"status"}))
        state=result.get("status",{})
        if state.get("publishing_phase",{}).get("status")=="complete" and state.get("video_status")=="ready":
            return "posted","Facebook confirms publishing and video readiness."
        if state.get("video_status")=="error" or any(state.get(k,{}).get("status")=="error" for k in ("uploading_phase","processing_phase","publishing_phase")):
            return "failed","Facebook reports processing or publishing failure."
        return "processing","Facebook is processing; verify Page dashboard."
    if platform=="tiktok":
        result=tiktok_data(call("POST",TIK+"/status/fetch/",headers=headers,json={"publish_id":ref}))
        state=result.get("status")
        if state=="SEND_TO_USER_INBOX":
            return "uploaded","Draft is in TikTok inbox. Open TikTok to edit and publish."
        if state=="PUBLISH_COMPLETE":
            return "posted","TikTok confirms publication."
        if state=="FAILED":
            return "failed","TikTok reports failure. Review in TikTok."
        return "processing","TikTok is processing the draft."
    raise ValueError("Unknown platform.")

