# openCV import
import cv2 as cv
import sys
import numpy as np


# Keycode definitions
ESC_KEY = 27
Q_KEY = 113

#Q7
def compute_mean(frames, M):
    # Récupération hauteur/largeur
    H, W = frames[0].shape

    acc = np.zeros((H, W), dtype=np.float32)

    # Parcours des M images
    for k in range(M):
        m_im = frames[k]                
        for i in range(H):
            for j in range(W):
                acc[i][j] += m_im[i][j]  # accumulation pixel par pixel

    # Calcul de la moyenne
    acc /= M

    # Conversion explicite en uint8 comme demandé
    mean_img = np.array(acc, dtype=np.uint8)

    return mean_img

#Q9
def detect_road_from_mean(mean_img, thresh=100):


    _, mask = cv.threshold(mean_img, thresh, 255, cv.THRESH_BINARY)

    # Nettoyage du masque (optionnel mais propre)
    kernel = np.ones((5, 5), np.uint8)
    mask = cv.morphologyEx(mask, cv.MORPH_OPEN, kernel)
    mask = cv.morphologyEx(mask, cv.MORPH_CLOSE, kernel)

    return mask

#Q10
def detect_cars(current_frame, background, diff_thresh=80):


    #Différence absolue entre image courante et fond
    diff = cv.absdiff(current_frame, background)

    #Seuillage pour obtenir un masque binaire
    _, cars_mask = cv.threshold(diff, diff_thresh, 255, cv.THRESH_BINARY)

    #Nettoyage (facultatif mais conseillé)
    kernel = np.ones((5, 5), np.uint8)
    cars_mask = cv.morphologyEx(cars_mask, cv.MORPH_OPEN, kernel)

    #Extraction des voitures
    cars_only = cv.bitwise_and(current_frame, cars_mask)

    return cars_mask, cars_only, diff

# Q14
def find_contours(cars_mask, min_area=100):

    #contours sur le masque binaire
    contours, hierarchy = cv.findContours(cars_mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

    cars_contours = []

    #conversion du masque en BGR pour pouvoir dessiner en couleur
    output = cv.cvtColor(cars_mask, cv.COLOR_GRAY2BGR)

    for cnt in contours:
        area = cv.contourArea(cnt)
        if area < min_area:
            continue  # on ignore le bruit

        cars_contours.append(cnt)

        x, y, w, h = cv.boundingRect(cnt)
        cv.rectangle(output, (x, y), (x + w, y + h), (0, 255, 0), 2)

    return output, cars_contours

#Q15
def detect_cars_with_bboxes(current_frame, background, road_mask=None, diff_thresh=60, min_area=150):

    # Détection de base (Q10)
    cars_mask, cars_only, diff = detect_cars(current_frame, background, diff_thresh=diff_thresh)

    # Si on veut limiter à la route (optionnel)
    if road_mask is not None:
        cars_mask = cv.bitwise_and(cars_mask, road_mask)

    # Contours sur le masque binaire
    contours, _ = cv.findContours(cars_mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

    # On dessine sur une version couleur de la frame
    output = cv.cvtColor(current_frame, cv.COLOR_GRAY2BGR)
    car_count = 0

    for cnt in contours:
        area = cv.contourArea(cnt)
        if area < min_area:
            continue

        x, y, w, h = cv.boundingRect(cnt)
        cv.rectangle(output, (x, y), (x + w, y + h), (0, 255, 0), 2)
        car_count += 1

    return output, cars_mask, diff, car_count


def main():
    # Define variables
    filename = sys.argv[1] if len(sys.argv) > 1 else '../video.avi'

    # Reading the image (and forcing it to grayscale)
    cap = cv.VideoCapture(filename)

    run = cap.isOpened()
   # Making sure the capture has opened successfully
    if not run:
        # capture opening has failed we cannot do anything :'(
        print("capture opening has failed we cannot do anything :'(")
        sys.exit()

    #Q2
    N = cap.get(cv.CAP_PROP_FRAME_COUNT)
    print("Nombre d'images dans la vidéo :", N)

    #Q3
    fps = cap.get(cv.CAP_PROP_FPS)
    print("Fréquence d'images (fps) :", fps)
    duree = N/fps
    print("Durée de la vidéo: ", duree)

    # Q4
    width  = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT))
    print("Résolution de la vidéo : {} x {}".format(width, height))

    #Q6
    frames = []

    #Creating a window to display some images
    cv.namedWindow("Original video")
    cv.namedWindow("Gray video")
   
    # A key that we use to store the user keyboard input
    key = None
    # Waiting for the user to press ESCAPE before exiting the application
   
    while key != ESC_KEY and key!= Q_KEY:
        ret, im = cap.read()

        if not ret:
            print("Fin de la vidéo ou erreur de lecture.")
            break

        # Turning im into grayscale and storing it in imGray
        #Q5
        imGray = cv.cvtColor(im, cv.COLOR_BGR2GRAY)
        #Q6
        frames.append(imGray)
       
       
        #cv.imshow("Original video", im)
        #cv.imshow("Gray video", imGray)
       
        # Look for pollKey documentation
        key = cv.pollKey()
   
    print("Nombre d'images dans frames: ", len(frames))

    # Q7
    M = 200
    mean_img = compute_mean(frames, M)
    #cv.imshow("Mean image", mean_img)

    #Q9
    road_mask = detect_road_from_mean(mean_img, thresh=100)
    #cv.imshow("Road mask", road_mask)

    road_only = cv.bitwise_and(frames[0], road_mask)
    #cv.imshow("Road only", road_only)

    #Q10
    current = frames[0]          # déjà en niveaux de gris
    background = mean_img        # image moyenne

    cars_mask, cars_only, diff = detect_cars(current, background)

    #cv.imshow("Difference", diff)
    #cv.imshow("Cars mask", cars_mask)
    #cv.imshow("Cars only", cars_only)

    #Q12
    num_labels, labels = cv.connectedComponents(cars_mask)
    nb_voitures = num_labels - 1  # on enlève le fond
    print("Nombre de voitures détectées :", nb_voitures)

    #Q14
    contours_img, cars_contours = find_contours(cars_mask, min_area=100)
    print("Nombre de voitures détectées (findContours) :", len(cars_contours))
    #cv.imshow("Cars contours", contours_img)

    #Q15
    bboxes_img, cars_mask_bboxes, diff_bboxes, nb_voitures_bboxes = detect_cars_with_bboxes(current_frame=current, background=background, road_mask=None, diff_thresh=60, min_area=150)
    print("Nombre de voitures détectées (méthode bbox, frame fixe) :", nb_voitures_bboxes)
    cv.imshow("Cars with bboxes (frame 0)", bboxes_img)

    print("Lancement du mode flux vidéo (ESC ou Q pour quitter)...")

    idx = 0
    key = None
    while key != ESC_KEY and key != Q_KEY:
        if idx >= len(frames):
            idx = 0  # on boucle sur la vidéo en mémoire

        current = frames[idx]          
        background = mean_img          

        # Détection des voitures + bboxes sur cette frame
        bboxes_img, cars_mask_stream, diff_stream, car_count = detect_cars_with_bboxes(
            current_frame=current,
            background=background,
            road_mask=None,      # ou road_mask si tu veux limiter à la route
            diff_thresh=60,
            min_area=150
        )

        # Affichage
        cv.imshow("Gray video (stream)", current)
        cv.imshow("Cars mask (stream)", cars_mask_stream)
        cv.imshow("Cars with bboxes (stream)", bboxes_img)

        key = cv.pollKey()
        idx += 1

    # release cap
    cap.release()
    # Destroying all OpenCV windows
    cv.destroyAllWindows()
   

if __name__ == "__main__":
    main()