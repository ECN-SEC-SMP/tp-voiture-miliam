"""
cat /etc/ld.so.preload 2>/dev/null || echo "no ld.so.preload"
readlink -f /lib/x86_64-linux-gnu/libpthread.so.0
dpkg -S /lib/x86_64-linux-gnu/libpthread.so.0
ldconfig -p | grep libpthread
sudo ldconfig
ldconfig -p | grep libpthread
unset GTK_PATH
unset LD_LIBRARY_PATH
unset GIO_MODULE_DIR

jsp trop


"""
# openCV import
import cv2 as cv
import sys,os
import numpy as np




# Keycode definitions
ESC_KEY = 27
Q_KEY = 113


def compute_mean(frames, M):
   H, W = frames[0].shape
   acc = np.zeros((H, W), dtype=np.float32)
   for k in range(M):
       m_im = frames[k]               
       for i in range(H):
           for j in range(W):
               acc[i][j] += m_im[i][j]
   acc /= M
   mean_img = np.array(acc, dtype=np.uint8)
   return mean_img


def main():
    # Define variables
    filename = sys.argv[1] if len(sys.argv) > 1 else './video/video.avi'
    frames = []

    # Reading the image (and forcing it to grayscale)
    cap = cv.VideoCapture(filename)
    print("résolution: ",cap.get(cv.CAP_PROP_FRAME_WIDTH),cap.get(cv.CAP_PROP_FRAME_HEIGHT))
    print("fps: ",cap.get(cv.CAP_PROP_FPS))
    print("nb frames: ",cap.get(cv.CAP_PROP_FRAME_COUNT))
    run = cap.isOpened()
   # Making sure the capture has opened successfully
    if not run:
        # capture opening has failed we cannot do anything :'(
        print("capture opening has failed we cannot do anything :'(")
        sys.exit()

    #Creating a window to display some images
    cv.namedWindow("Original video")
    cv.namedWindow("Gray video")
    
    # A key that we use to store the user keyboard input
    key = None
    frames = []

    # Waiting for the user to press ESCAPE before exiting the application
    while key != ESC_KEY and key!= Q_KEY:
        ret, im = cap.read()
        if not ret:
            print("vidéo finie (ou pas jouée)")
            break
        
        imGray = cv.cvtColor(im, cv.COLOR_BGR2GRAY)
        
        cv.imshow("Original video", im)
        cv.imshow("Gray video", imGray)
        
        # Look for pollKey documentation
        #key = cv.waitKey(33) #30 fps vite fait 
        #key = cv.pollKey()
        frames.append(imGray)
    
    # release cap
    cap.release()
    # Destroying all OpenCV windows
    cv.destroyAllWindows()



    '''
    print("Calcul de la moyenne")
    moy500 = compute_mean(frames, 500)

    print("Calcul du masque route")
    _, mask = cv.threshold(moy500, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU)

    route_moy = cv.bitwise_and(moy500, mask)

    cv.imshow("Moyenne 500", moy500)
    cv.imshow("Masque", mask)
    cv.imshow("Route extraite", route_moy)
    cv.waitKey(0)
    cv.destroyAllWindows()



    # Waiting for the user to press ESCAPE before exiting the application
    while key != ESC_KEY and key!= Q_KEY:
        ret, im = cap.read()
        if not ret:
            print("vidéo finie (ou pas jouée)")
            break
        
        imGray = cv.cvtColor(im, cv.COLOR_BGR2GRAY)
        graymoy500 = cv.bitwise_and(imGray, mask)
        #cv.imshow("Original video", im)
        cv.imshow("voitures", graymoy500)
        
        # Look for pollKey documentation
        key = cv.waitKey(33) #30 fps vite fait 
        #key = cv.pollKey()
        frames.append(imGray)
    
    # release cap
    cap.release()
    # Destroying all OpenCV windows
    cv.destroyAllWindows()

    '''
    print("Calcul de la moyenne")
    moy500 = compute_mean(frames, 500)

    print("Calcul du masque route")
    _, mask = cv.threshold(moy500, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU)
    route_moy = cv.bitwise_and(moy500, mask)
    road_background = route_moy.copy()

    cap.release()
    cv.destroyAllWindows()

    cap = cv.VideoCapture(filename)
    key = None
    kernel = np.ones((5, 5), np.uint8)

    while key != ESC_KEY and key != Q_KEY:
        ret, im = cap.read()
        if not ret:
            break
        imGray = cv.cvtColor(im, cv.COLOR_BGR2GRAY)
        road_frame = cv.bitwise_and(imGray, mask)
        diff = cv.absdiff(road_frame, road_background)
        _, cars_mask = cv.threshold(diff, 30, 255, cv.THRESH_BINARY)
        cars_mask = cv.morphologyEx(cars_mask, cv.MORPH_CLOSE, kernel)
        cars_mask = cv.morphologyEx(cars_mask, cv.MORPH_OPEN, kernel)
        cars_only = cv.bitwise_and(im, im, mask=cars_mask)

        num_labels, labels = cv.connectedComponents(cars_mask)
        nb_voitures = num_labels - 1
        display = cars_only.copy()
        cv.putText(display, str(nb_voitures), (20, 40), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        cv.imshow("Masque voitures", cars_mask)
        cv.imshow("Voitures seules", display)
        key = cv.waitKey(33)

    cap.release()
    cv.destroyAllWindows()


if __name__ == "__main__":
    main()
