from backend.supabase_client import supabase

def get_posts(token):
    return supabase.request(
        "posts?select=id,student_id,content,created_at&order=created_at.desc",
        token=token
    )

def create_post(token, student_id, content):
    content = content.strip()

    if not content or len(content) > 2000:
        raise ValueError("Post must contain 1–2000 characters.")

    return supabase.request(
        "posts",
        method="POST",
        token=token,
        data={
            "student_id": student_id,
            "content": content
        }
    )

def delete_post(token, post_id):
    return supabase.request(
        f"posts?id=eq.{post_id}",
        method="DELETE",
        token=token
    )
