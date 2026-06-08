/* -----------------------------------------------
/* Particles.js - v2.0.0
/* ----------------------------------------------- */

var particlesJS = function(tag_id, params){

  var canvas_el = document.querySelector('#'+tag_id+' > canvas');

  /* particles.js variables */
  var p = {
    particles: {
      number: {
        value: 400,
        density: {
          enable: true,
          value_area: 800
        }
      },
      color: {
        value: '#fff'
      },
      shape: {
        type: 'circle',
        stroke: {
          width: 0,
          color: '#fff'
        },
        polygon: {
          nb_sides: 5
        }
      },
      opacity: {
        value: 0.5,
        random: false,
        anim: {
          enable: false,
          speed: 2,
          opacity_min: 0.1,
          sync: false
        }
      },
      size: {
        value: 2,
        random: true,
        anim: {
          enable: false,
          speed: 20,
          size_min: 0.1,
          sync: false
        }
      },
      line_linked: {
        enable: true,
        distance: 100,
        color: '#fff',
        opacity: 0.4,
        width: 1
      },
      move: {
        enable: true,
        speed: 2,
        direction: 'none',
        random: false,
        straight: false,
        out_mode: 'out',
        attract: {
          enable: false,
          rotateX: 600,
          rotateY: 600
        }
      }
    },
    interactivity: {
      detect_on: 'canvas',
      events: {
        onhover: {
          enable: true,
          mode: 'grab'
        },
        onclick: {
          enable: true,
          mode: 'push'
        },
        resize: true
      },
      modes: {
        grab: {
          distance: 100,
          line_linked: {
            opacity: 0.5
          }
        },
        bubble: {
          distance: 200,
          size: 10,
          duration: 0.4
        },
        repulse: {
          distance: 200,
          duration: 0.4
        },
        push: {
          particles_nb: 4
        },
        remove: {
          particles_nb: 2
        }
      }
    },
    retina_detect: false
  };

  var config = {
    'particles': {
      'number': {
        'value': 80,
        'density': {
          'enable': true,
          'value_area': 800
        }
      },
      'color': {
        'value': '#00d2ff'
      },
      'shape': {
        'type': 'circle',
        'stroke': {
          'width': 0,
          'color': '#ffffff'
        },
        'polygon': {
          'nb_sides': 5
        }
      },
      'opacity': {
        'value': 0.5,
        'random': true,
        'anim': {
          'enable': true,
          'speed': 1,
          'opacity_min': 0.1,
          'sync': false
        }
      },
      'size': {
        'value': 3,
        'random': true,
        'anim': {
          'enable': true,
          'speed': 3,
          'size_min': 0.1,
          'sync': false
        }
      },
      'line_linked': {
        'enable': true,
        'distance': 150,
        'color': '#00d2ff',
        'opacity': 0.4,
        'width': 1
      }
    },
    'interactivity': {
      'detect_on': 'canvas',
      'events': {
        'onhover': {
          'enable': true,
          'mode': 'grab'
        },
        'onclick': {
          'enable': true,
          'mode': 'push'
        },
        'resize': true
      },
      'modes': {
        'grab': {
          'distance': 100,
          'line_linked': {
            'opacity': 0.5
          }
        },
        'push': {
          'particles_nb': 4
        }
      }
    },
    'retina_detect': true
  };

  /* params - options to override default config */
  if(params){
    Object.keys(params).forEach(function(key) {
      config[key] = params[key];
    });
  }

  p = config;

  /* convert hex colors to rgb */
  var color = hexToRgb(p.particles.color.value);

  /* connect to canvas */
  var canvas_el = document.createElement('canvas');
  canvas_el.style.width = "100%";
  canvas_el.style.height = "100%";
  document.querySelector('#'+tag_id).appendChild(canvas_el);
  var context = canvas_el.getContext('2d');

  /* particles variables */
  var particles = {};

  /* create particles array */
  function createParticles() {
    for(var i = 0; i < p.particles.number.value; i++) {
      particles['particle_' + i] = new Particle(
        i,
        {
          x: canvas_el.width,
          y: canvas_el.height
        }
      );
    }
  }

  /* update particles */
  function updateParticles() {
    for(var i = 0; i < p.particles.number.value; i++) {
      particles['particle_' + i].update(context);
    }
  }

  /* draw particles */
  function drawParticles() {
    context.clearRect(0, 0, canvas_el.width, canvas_el.height);
    for(var i = 0; i < p.particles.number.value; i++) {
      particles['particle_' + i].draw(context);
    }
  }

  /* animation loop */
  function animate() {
    updateParticles();
    drawParticles();
    requestAnimationFrame(animate);
  }

  /* Window resize */
  window.addEventListener('resize', function(){
    canvas_el.width = canvas_el.parentElement.clientWidth;
    canvas_el.height = canvas_el.parentElement.clientHeight;
    for(var i = 0; i < p.particles.number.value; i++) {
      particles['particle_' + i].updateBounds(canvas_el.width, canvas_el.height);
    }
  });

  /* Initialize particles */
  createParticles();
  animate();

  /* Particle class */
  function Particle(index, position) {
    var _this = this;

    /* set initial position */
    _this.x = position.x;
    _this.y = position.y;

    /* set particle size */
    _this.size = p.particles.size.random ? Math.random() * p.particles.size.value : p.particles.size.value;

    /* set particle color */
    _this.color = p.particles.color.value;

    /* set particle velocity */
    _this.velocity = {
      x: (Math.random() - 0.5) * p.particles.move.speed,
      y: (Math.random() - 0.5) * p.particles.move.speed
    };

    /* draw particle */
    _this.draw = function(context) {
      context.beginPath();
      context.arc(_this.x, _this.y, _this.size, 0, Math.PI * 2, false);
      context.fillStyle = _this.color;
      context.fill();
    };

    /* update particle position */
    _this.update = function(context) {
      var canvas_el = document.querySelector('#'+tag_id+' > canvas');
      
      /* change particle position */
      _this.x += _this.velocity.x;
      _this.y += _this.velocity.y;

      /* check particle boundaries */
      _this.updateBounds(canvas_el.width, canvas_el.height);

      /* particle color */
      var color = hexToRgb(p.particles.color.value);

      /* draw line linked particles */
      for(var j = i + 1; j < p.particles.number.value; j++) {
        var p2 = particles['particle_' + j];
        var dx = _this.x - p2.x;
        var dy = _this.y - p2.y;
        var dist = Math.sqrt(dx * dx + dy * dy);

        if(dist < p.particles.line_linked.distance) {
          context.beginPath();
          context.moveTo(_this.x, _this.y);
          context.lineTo(p2.x, p2.y);
          context.strokeStyle = 'rgba('+color.r+','+color.g+','+color.b+','+(1-dist/p.particles.line_linked.distance)+')';
          context.lineWidth = 1;
          context.stroke();
        }
      }
    };

    /* update particle boundaries */
    _this.updateBounds = function(width, height) {
      if(_this.x > canvas_el.width + _this.size) _this.x = -_this.size;
      if(_this.x < -_this.size) _this.x = canvas_el.width + _this.size;
      if(_this.y > canvas_el.height + _this.size) _this.y = -_this.size;
      if(_this.y < -_this.size) _this.y = canvas_el.height + _this.size;
    };
  }

  /* Helper - Hex to RGB */
  function hexToRgb(hex) {
    var result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
    return result ? {
      r: parseInt(result[1], 16),
      g: parseInt(result[2], 16),
      b: parseInt(result[3], 16)
    } : {r: 0, g: 200, b: 255};
  }

};

/* simple function to create particles */
window.particlesJS = particlesJS;
