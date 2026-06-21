#include "data.h"
#include <GL/gl.h>
//#include <GL/glu.h>
void putLight(int x,int y,int z){
    glBegin(GL_QUADS);
    glVertex3f(x,y+5,z);
    glVertex3f(x+3,y+5,z);
    glVertex3f(x+3,y,z);
    glVertex3f(x,y,z);
    glEnd();
    glBegin(GL_QUADS);
    glVertex3f(x,y,z+3);
    glVertex3f(x+3,y,z+3);
    glVertex3f(x+3,y+5,z+3);
    glVertex3f(x,y+5,z+3);
    glEnd();
    glBegin(GL_QUADS);
    glVertex3f(x,y,z);
    glVertex3f(x,y,z+3);
    glVertex3f(x,y+5,z+3);
    glVertex3f(x,y+5,z);
    glEnd();
    glBegin(GL_QUADS);
    glVertex3f(x+3,y+5,z);
    glVertex3f(x+3,y+5,z+3);
    glVertex3f(x+3,y,z+3);
    glVertex3f(x+3,y,z);
    glEnd();
    glBegin(GL_QUADS);
    glVertex3f(x+3,y,z);
    glVertex3f(x+3,y,z+3);
    glVertex3f(x,y,z+3);
    glVertex3f(x,y,z);
    glEnd();
    glBegin(GL_QUADS);
    glVertex3f(x,y+5,z);
    glVertex3f(x,y+5,z+3);
    glVertex3f(x+3,y+5,z+3);
    glVertex3f(x+3,y+5,z);
    glEnd();
}
void draw(){
   for(int i=0;i<3000;i++){
    putLight (xpos[i],ypos[i],zpos[i]);
    ypos[i]+=1;
    }
}
