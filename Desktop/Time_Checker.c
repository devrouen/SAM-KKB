#include <stdio.h>
#include <stdbool.h>
#include <time.h>
#include <string.h>
#include <ctype.h>


struct CINEMA{
    char T1[10];
    char T2[10];
    char T3[10];
}cine;

void convertTo24HourFormat(int *hour, int *minute, bool *isAM) {
    if (*isAM && *hour == 12) {
        *hour = 0;
    } else if (!*isAM && *hour < 12) {
        *hour += 12;
    }
}

bool isTimePassed(int hour, int minute) {
    time_t currentTime = time(NULL);
    struct tm *timeInfo = localtime(&currentTime);

    int currentHour = timeInfo->tm_hour;
    int currentMinute = timeInfo->tm_min;

    if (hour < currentHour || (hour == currentHour && minute <= currentMinute)) {
        return true;
    }

    return false;
}

void convertINTtoCHAR(int hour, int min, bool isAM){
    if(isAM){
        strcpy(cine.T1, (printf("%2d:%02d AM", hour, min)));
    }

    if(!isAM){
        strcpy(cine.T1, (printf("%2d:%02d PM", hour, min)));
    }

    printf("%s", cine.T1);
}


int main() {
    int hour, minute;
    bool isAM;

    printf("Enter the time in 12-hour format (HH:MM AM/PM): ");
    scanf("%d %d", &hour, &minute);

    char meridian[3];
    scanf("%2s", meridian);
    stringUPPERCASE(meridian);

    timeCHECKER(&hour, &minute, meridian);

    if (meridian[0] == 'A' || meridian[0] == 'a') {
        isAM = true;
    } else {
        isAM = false;
    }

    //convertINTtoCHAR(hour, minute, isAM);
    convertTo24HourFormat(&hour, &minute, &isAM);

    if (isTimePassed(hour, minute)) {
        printf("The input time has already passed.\n");
    } else {
        printf("The input time is in the future.\n");
    }

    return 0;
}

void stringUPPERCASE(char stringDATA[]){
    int i;

    for(i = 0; stringDATA[i]; i++){
        stringDATA[i] = toupper(stringDATA[i]);
    }
}

void timeCHECKER(int *hour, int *min, char *meridian[]){
    int correct = 0;

    while(!correct){
        if(*hour < 1 || *hour > 12){
            printf("Invalid input. Enter between 1-12 for hour. Enter again!\n");
            printf("Enter the corrected input for hour: ");
            scanf("%d", &(*hour));
        }if(*min < 0 || *min > 59){
            printf("Invalid input. Enter between 00-59 for minute. Enter again!\n");
            printf("Enter the corrected input for minute: ");
            scanf("%d", &(*min));
        }if(strcmp(meridian, "AM") != 0 || strcmp(meridian, "PM") != 0){
            printf("Invalid input. Enter between 1-12 for hour. Enter again!\n");
            printf("\nEnter the corrected input for minute: ");
            scanf("%2s", meridian);
            }

        else{
            correct = 1;
            return;
        }
    }
}
