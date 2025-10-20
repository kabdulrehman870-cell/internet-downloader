from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from downloader import download_media, cleanup_old_files
import os
import threading

app = Flask(__name__)
app.secret_key = "your-secret-key-change-this-in-production"

# Root directory for temporary downloads
DOWNLOAD_FOLDER = os.path.join(os.getcwd(), "downloads")
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)


@app.route("/")
def index():
    """Main page"""
    return render_template("index.html")


@app.route("/download", methods=["POST"])
def download():
    """Handle download requests"""
    try:
        url = request.form.get("url")
        platform = request.form.get("platform")
        format_choice = request.form.get("format")
        
        print(f"DEBUG: Received URL: {url}")
        print(f"DEBUG: Platform: {platform}")
        print(f"DEBUG: Format: {format_choice}")

        # Validation
        if not url or not platform or not format_choice:
            flash("⚠️ Please fill in all fields correctly.")
            return redirect(url_for("index"))

        print("DEBUG: Starting download...")
        # Process download
        success, result = download_media(url, platform, format_choice, DOWNLOAD_FOLDER)
        print(f"DEBUG: Download result - Success: {success}, Result: {result}")
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"ERROR in download route:\n{error_trace}")
        flash(f"❌ Server error: {str(e)}")
        return redirect(url_for("index"))

    if success:
        try:
            print(f"DEBUG: Sending file: {result}")
            # Get filename from path
            filename = os.path.basename(result)
            
            # Send file to user with proper response
            response = send_file(
                result, 
                as_attachment=True,
                download_name=filename,
                mimetype='application/octet-stream'
            )
            
            # Schedule cleanup
            def delayed_cleanup():
                import time
                time.sleep(10)
                try:
                    if os.path.exists(result):
                        os.remove(result)
                        print(f"Cleaned up: {result}")
                except Exception as e:
                    print(f"Cleanup error: {e}")
            
            cleanup_thread = threading.Thread(target=delayed_cleanup)
            cleanup_thread.daemon = True
            cleanup_thread.start()
            
            return response
            
        except Exception as e:
            import traceback
            print(f"ERROR sending file:\n{traceback.format_exc()}")
            flash(f"⚠️ File download error: {str(e)}")
            return redirect(url_for("index"))
    else:
        print(f"DEBUG: Download failed - {result}")
        flash(result)
        return redirect(url_for("index"))


# Cleanup old files on startup
cleanup_old_files(DOWNLOAD_FOLDER, max_age_hours=1)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)  