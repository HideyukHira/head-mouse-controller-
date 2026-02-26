import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import sys

# PyAutoGUIの設定
pyautogui.FAILSAFE = True  # 画面の四隅にマウスを持っていくと停止するセーフティ機能
pyautogui.PAUSE = 0        # 処理遅延をなくす（スムーズな追従のため）

def main():
    # MediaPipe Face Meshの初期化
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

    # 1. 初期化: カメラ起動、画面サイズ取得
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("エラー: カメラを開けませんでした。USBカメラが接続されているか確認してください。")
        sys.exit(1)

    screen_w, screen_h = pyautogui.size()
    
    # 最初のフレームを読み込んでカメラの解像度を取得
    ret, frame = cap.read()
    if not ret:
        print("エラー: カメラから映像を取得できませんでした。")
        sys.exit(1)
    cam_h, cam_w, _ = frame.shape

    # パラメータ設定
    alpha = 0.3              # 指数移動平均（EMA）の係数 (0.2〜0.5を推奨)
    sensitivity = 2.0        # 感度係数（相対的な移動量を何倍にするか）
    
    # マウスカーソルの初期位置（画面中央）
    p_current_x, p_current_y = screen_w / 2, screen_h / 2
    p_old_x, p_old_y = p_current_x, p_current_y
    
    # 前回の鼻の座標
    prev_nose_x, prev_nose_y = None, None

    print("=========================================")
    print("Project 'Antigravity' (v0.1) 起動完了")
    print("=========================================")
    print("- カメラの映像上で 'q' キーを押すと終了します。")
    print("- 緊急停止したい場合は、マウスを画面の四隅に移動させてください。")

    # 2. ループ開始
    while cap.isOpened():
        success, image = cap.read()
        if not success:
            print("映像の取得に失敗しました。")
            break

        # ① フレーム読み込み ➡ 左右反転（鏡合わせの動きにするため）
        image = cv2.flip(image, 1)

        # MediaPipeはRGB画像を必要とするための変換
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # ② MediaPipeで顔のランドマークを検出
        results = face_mesh.process(image_rgb)

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # ③ 「鼻の先端」の座標を取得 (Index 1)
                nose_landmark = face_landmarks.landmark[1]
                
                # 正規化された座標(0.0〜1.0)をピクセル座標に変換
                nose_x = nose_landmark.x * cam_w
                nose_y = nose_landmark.y * cam_h

                # 描画用: 鼻の先端に緑のマーカーを表示
                cv2.circle(image, (int(nose_x), int(nose_y)), 5, (0, 255, 0), -1)

                if prev_nose_x is not None and prev_nose_y is not None:
                    # ④ 前回の座標と比較し、移動量を計算
                    dx = nose_x - prev_nose_x
                    dy = nose_y - prev_nose_y

                    # 移動量に対する感度調整とスケーリング
                    # カメラと画面の解像度の比率を乗算して移動量を画面基準に合わせる
                    move_x = dx * sensitivity * (screen_w / cam_w)
                    move_y = dy * sensitivity * (screen_h / cam_h)

                    # 現在の累積座標（仮想的なカーソル座標）を更新
                    p_current_x += move_x
                    p_current_y += move_y

                    # 画面外に出ないようにクランプ処理（制限）
                    p_current_x = max(0, min(screen_w, p_current_x))
                    p_current_y = max(0, min(screen_h, p_current_y))

                    # ⑤ スムージング処理を適用（指数移動平均 EMA）
                    p_new_x = alpha * p_current_x + (1 - alpha) * p_old_x
                    p_new_y = alpha * p_current_y + (1 - alpha) * p_old_y

                    # ⑥ pyautogui.moveTo() でカーソルを移動
                    try:
                        # 浮動小数点を整数化して渡す
                        pyautogui.moveTo(int(p_new_x), int(p_new_y))
                    except pyautogui.FailSafeException:
                        print("\nセーフティ機能(FailSafe)が作動しました。プログラムを終了します。")
                        cap.release()
                        cv2.destroyAllWindows()
                        sys.exit(0)

                    # 次のフレームのために古い座標を更新
                    p_old_x, p_old_y = p_new_x, p_new_y

                # 現在の鼻の座標を「前回」として保存
                prev_nose_x, prev_nose_y = nose_x, nose_y

        # カメラ映像をウィンドウで表示
        cv2.imshow('Project "Antigravity"', image)

        # ⑦ 'q' が押されたら終了
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("終了コマンドを受信しました。")
            break

    # 終了処理
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
