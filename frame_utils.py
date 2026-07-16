def should_run_inference(last_run_time, current_time, interval_seconds):
    if last_run_time is None:
        return True
    return (current_time - last_run_time) >= interval_seconds


def should_process_frame(frame_counter, process_every_n_frames):
    if process_every_n_frames <= 1:
        return True
    return frame_counter % process_every_n_frames == 0
